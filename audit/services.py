"""audit.record(): the only way modules write audit events (ADR-007)."""

from __future__ import annotations

from typing import Any

from .middleware import current_request_id
from .models import AuditEvent

# Personal fields: we log that they changed, never their values.
PERSONAL_FIELDS = {
    "first_name",
    "last_name",
    "email",
    "phone",
    "notes",
    "details",
    "target_name",
    "organization_name",
}
REDACTED = "(changed)"


def actor_label(user) -> str:
    if user is None or not getattr(user, "is_authenticated", False):
        return "system"
    return f"user:{user.get_username()}"


def target_label(obj) -> str:
    return f"{obj._meta.app_label}.{obj.__class__.__name__}#{obj.pk}"


def redact(changes: dict[str, Any]) -> dict[str, Any]:
    return {k: (REDACTED if k in PERSONAL_FIELDS else v) for k, v in changes.items()}


def record(*, actor, action: str, target, changes: dict | None = None, on_behalf_of: str = ""):
    actor_str = actor if isinstance(actor, str) else actor_label(actor)
    target_str = target if isinstance(target, str) else target_label(target)
    return AuditEvent.objects.create(
        actor=actor_str,
        on_behalf_of=on_behalf_of,
        action=action,
        target=target_str,
        changes=redact(changes or {}),
        request_id=current_request_id(),
    )


def diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Return {field: "old -> new"} for changed fields, values as strings."""
    out = {}
    for key, new in after.items():
        old = before.get(key)
        if old != new:
            out[key] = f"{_s(old)} -> {_s(new)}"
    return out


def _s(value) -> str:
    return "" if value is None else str(value)
