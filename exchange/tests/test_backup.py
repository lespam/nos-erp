import io
import json
import zipfile

import pytest

from crm import services as crm
from erp import services as erp
from erp.models import FundingOpportunity
from exchange import backup


def _wipe():
    from django.db import connection

    with connection.cursor() as c:
        for t in (
            "crm_activity",
            "crm_lead",
            "erp_workitem",
            "erp_grantaward",
            "erp_stagechange",
            "erp_fundingopportunity",
            "erp_project",
            "erp_program",
            "crm_relationship",
            "crm_contact",
            "audit_event",
        ):
            c.execute(f"DELETE FROM {t}")


def test_backup_round_trip(user):
    org, _ = crm.get_or_create_organization(user=user, name="Org")
    erp.create_opportunity(user=user, title="Grant A", funder=org, owner=user)
    _, blob = backup.build_zip(user=user)
    with pytest.raises(backup.BackupError):
        backup.restore_zip(blob)  # not empty
    _wipe()
    manifest = backup.restore_zip(blob)
    assert manifest["counts"]["erp.FundingOpportunity"] == 1
    opp = FundingOpportunity.objects.get()
    assert opp.funder.organization_name == "Org" and opp.owner == user


def test_tampered_backup_is_rejected(user):
    _, blob = backup.build_zip(user=user)
    src = zipfile.ZipFile(io.BytesIO(blob))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        zf.writestr("manifest.json", src.read("manifest.json"))
        zf.writestr("data.json", src.read("data.json") + b" ")
    with pytest.raises(backup.BackupError, match="Checksum"):
        backup.read_zip(out.getvalue())


def test_unexpected_files_are_rejected():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        zf.writestr("manifest.json", json.dumps({"format": backup.FORMAT, "version": 1}))
        zf.writestr("data.json", "[]")
        zf.writestr("../evil.txt", "x")
    with pytest.raises(backup.BackupError):
        backup.read_zip(out.getvalue())
