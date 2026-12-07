from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from audit.models import AuditEvent
from erp import services
from erp.models import GrantAward, Stage


@pytest.fixture
def opp(user):
    return services.create_opportunity(user=user, title="Test grant")


def test_create_logs_history_and_audit(opp):
    assert opp.stage_changes.count() == 1
    assert AuditEvent.objects.filter(action="opportunity.create").exists()


def test_lost_requires_reason(opp, user):
    with pytest.raises(ValidationError):
        services.change_stage(opp, user=user, to_stage=Stage.LOST)
    services.change_stage(opp, user=user, to_stage=Stage.LOST, reason="Not eligible")
    assert opp.close_reason == "Not eligible"


def test_won_creates_award_and_keeps_requested(opp, user):
    services.update_opportunity(opp, user=user, amount_requested=Decimal("5000"))
    with pytest.raises(ValidationError):
        services.change_stage(opp, user=user, to_stage=Stage.WON)
    services.change_stage(opp, user=user, to_stage=Stage.WON, amount_awarded=Decimal("4000"))
    award = GrantAward.objects.get(opportunity=opp)
    assert award.amount_awarded == Decimal("4000")
    opp.refresh_from_db()
    assert opp.amount_requested == Decimal("5000")
    with pytest.raises(ValidationError):
        services.change_stage(opp, user=user, to_stage=Stage.LOST, reason="x")


def test_update_rejects_stage_field(opp, user):
    with pytest.raises(ValidationError):
        services.update_opportunity(opp, user=user, stage=Stage.WON)


def test_submitted_is_not_in_deadlines(user):
    import datetime as dt

    from erp import selectors

    o = services.create_opportunity(user=user, title="Late", deadline=dt.date(2020, 1, 1))
    assert o in selectors.deadlines()
    services.change_stage(o, user=user, to_stage=Stage.SUBMITTED)
    assert o not in selectors.deadlines()
