"""Backup and restore as a zip file.

A backup zip holds exactly two files:
  manifest.json  format name, version, creation time, row counts, sha256 of data.json
  data.json      Django serialization of every app table (users by username only)

Backups contain personal data. Keep them in a private place (see docs/PRIVACY.md).
"""

from __future__ import annotations

import hashlib
import io
import json
import zipfile

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core import serializers
from django.db import transaction
from django.utils import timezone

from audit import services as audit

FORMAT = "nos-erp-backup"
VERSION = 1
MAX_DATA_BYTES = 200 * 1024 * 1024
APP_LABELS = ("crm", "erp", "audit")


class BackupError(ValueError):
    pass


def _models():
    # Order matters on restore: referenced rows first.
    order = [
        "crm.Contact",
        "crm.Relationship",
        "erp.Program",
        "erp.Project",
        "erp.FundingOpportunity",
        "erp.StageChange",
        "erp.GrantAward",
        "erp.WorkItem",
        "crm.Lead",
        "crm.Activity",
        "audit.AuditEvent",
    ]
    listed = [apps.get_model(name) for name in order]
    every = [m for label in APP_LABELS for m in apps.get_app_config(label).get_models()]
    missing = [m for m in every if m not in listed]
    if missing:
        raise BackupError(f"Backup order is missing models: {missing}")
    return listed


def build_zip(*, user) -> tuple[str, bytes]:
    models = _models()
    objects = []
    counts = {}
    for model in models:
        qs = model._default_manager.order_by("pk")
        counts[model._meta.label] = qs.count()
        objects.extend(qs)
    data = serializers.serialize("json", objects, use_natural_foreign_keys=True, indent=1).encode(
        "utf-8"
    )
    users = [
        {"username": u.get_username(), "first_name": u.first_name, "last_name": u.last_name}
        for u in get_user_model().objects.order_by("pk")
    ]
    manifest = {
        "format": FORMAT,
        "version": VERSION,
        "created_at": timezone.now().isoformat(),
        "counts": counts,
        "users": users,
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, indent=1))
        zf.writestr("data.json", data)
    audit.record(actor=user, action="export.backup_zip", target="*", changes=counts)
    name = f"nos-backup-{timezone.localtime():%Y%m%d-%H%M}.zip"
    return name, buf.getvalue()


def read_zip(blob: bytes) -> tuple[dict, bytes]:
    try:
        zf = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile as exc:
        raise BackupError("The file is not a zip archive.") from exc
    names = set(zf.namelist())
    if names != {"manifest.json", "data.json"}:
        raise BackupError("The zip must contain only manifest.json and data.json.")
    if zf.getinfo("data.json").file_size > MAX_DATA_BYTES:
        raise BackupError("data.json is too large.")
    manifest = json.loads(zf.read("manifest.json"))
    if manifest.get("format") != FORMAT or manifest.get("version") != VERSION:
        raise BackupError("This zip is not a NOS ERP backup of a supported version.")
    data = zf.read("data.json")
    if hashlib.sha256(data).hexdigest() != manifest.get("sha256"):
        raise BackupError("Checksum mismatch: the backup is damaged or was edited.")
    return manifest, data


def database_is_empty() -> bool:
    return not any(m._default_manager.exists() for m in _models())


@transaction.atomic
def restore_zip(blob: bytes, *, user=None) -> dict:
    """Load a backup into an EMPTY database (use `manage.py restore --fresh` to replace)."""
    manifest, data = read_zip(blob)
    if not database_is_empty():
        raise BackupError(
            "The database already has data. Restore into a fresh database: "
            "python manage.py restore <file.zip> --fresh"
        )
    User = get_user_model()
    for u in manifest.get("users", []):
        obj, created = User.objects.get_or_create(
            username=u["username"],
            defaults={"first_name": u.get("first_name", ""), "last_name": u.get("last_name", "")},
        )
        if created:
            obj.set_unusable_password()
            obj.save()
    allowed = {m._meta.label for m in _models()}
    for item in serializers.deserialize("json", data, handle_forward_references=True):
        if item.object._meta.label not in allowed:
            raise BackupError(f"Unexpected model in backup: {item.object._meta.label}")
        item.save()
    audit.record(
        actor=user if user is not None else "system",
        action="import.backup_zip",
        target="*",
        changes=manifest.get("counts", {}),
    )
    return manifest
