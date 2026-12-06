import pytest

from audit import services
from audit.models import AuditEvent, ImmutableError


def test_record_redacts_personal_fields(user):
    ev = services.record(
        actor=user,
        action="contact.update",
        target="crm.Contact#1",
        changes={"email": "a@b.org", "contact_type": "person"},
    )
    assert ev.changes == {"email": "(changed)", "contact_type": "person"}
    assert ev.actor == "user:tester"


def test_audit_is_insert_only(user):
    ev = services.record(actor=user, action="x", target="y")
    ev.action = "changed"
    with pytest.raises(ImmutableError):
        ev.save()
    with pytest.raises(ImmutableError):
        ev.delete()
    with pytest.raises(ImmutableError):
        AuditEvent.objects.all().delete()
    with pytest.raises(ImmutableError):
        AuditEvent.objects.update(action="z")
