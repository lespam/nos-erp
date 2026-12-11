import datetime as dt

import pytest
from django.core.exceptions import ValidationError

from audit.models import AuditEvent
from crm import services
from crm.models import Lead


@pytest.fixture
def lead(user):
    return services.create_lead(user=user, description="Ask a local club", target_name="Test Club")


def test_update_changes_fields_and_audits_names_only(user, lead):
    services.update_lead(lead, user=user, description="Ask the club's board")
    lead.refresh_from_db()
    assert lead.description == "Ask the club's board"
    ev = AuditEvent.objects.filter(action="lead.update").get()
    assert ev.changes == {"description": "changed"}


def test_update_rejects_closed_lead(user, lead):
    services.close_lead(lead, user=user, status="dropped", reason="No fit")
    with pytest.raises(ValidationError):
        services.update_lead(lead, user=user, description="x")


def test_expire_overdue_only(user, lead):
    today = dt.date(2026, 12, 11)
    lead.review_by = today - dt.timedelta(days=1)
    lead.save()
    fresh = services.create_lead(user=user, description="Later", review_by=today)
    assert services.expire_overdue_leads(user=user, today=today) == 1
    lead.refresh_from_db()
    fresh.refresh_from_db()
    assert lead.status == Lead.Status.EXPIRED and lead.close_reason
    assert fresh.status == Lead.Status.OPEN


def test_archive_requires_closed_and_keeps_record(user, lead):
    with pytest.raises(ValidationError):
        services.archive_lead(lead, user=user)
    services.close_lead(lead, user=user, status="expired", reason="Old")
    services.archive_lead(lead, user=user)
    lead.refresh_from_db()
    assert lead.status == Lead.Status.ARCHIVED and lead.archived_at
    assert Lead.objects.filter(pk=lead.pk).exists()


def test_lead_pages(client, user, lead):
    client.force_login(user)
    assert client.get(f"/leads/{lead.pk}/edit/").status_code == 200
    resp = client.post(
        f"/leads/{lead.pk}/edit/",
        {"description": "New text", "target_name": "Test Club", "source": "idea"},
    )
    assert resp.status_code == 302
    lead.refresh_from_db()
    assert lead.description == "New text"
