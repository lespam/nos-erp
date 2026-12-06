import datetime as dt

import pytest
from django.core.exceptions import ValidationError

from crm import services
from crm.models import Lead
from erp.models import WorkItem


def test_qualify_lead_creates_funder_and_opportunity(user):
    lead = services.create_lead(user=user, description="Try ACME", target_name="ACME Fund")
    opp = services.qualify_lead(lead, user=user, title="ACME Fund — Grant")
    lead.refresh_from_db()
    assert lead.status == Lead.Status.QUALIFIED
    assert lead.opportunity == opp
    assert opp.funder.organization_name == "ACME Fund"
    with pytest.raises(ValidationError):
        services.qualify_lead(lead, user=user, title="again")


def test_get_or_create_organization_dedupes(user):
    a, created_a = services.get_or_create_organization(user=user, name="Same Org")
    b, created_b = services.get_or_create_organization(user=user, name="  same org ")
    assert a == b and created_a and not created_b


def test_close_lead_requires_reason(user):
    lead = services.create_lead(user=user, description="x")
    with pytest.raises(ValidationError):
        services.close_lead(lead, user=user, status="dropped", reason="")


def test_activity_next_step_creates_work_item(user):
    org, _ = services.get_or_create_organization(user=user, name="Org")
    services.log_activity(
        user=user,
        contact=org,
        activity_type="call",
        subject="Intro call",
        date=dt.date(2026, 12, 1),
        next_step="Send budget",
        next_step_due=dt.date(2026, 12, 8),
    )
    item = WorkItem.objects.get()
    assert item.title == "Send budget" and item.contact == org
