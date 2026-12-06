"""Every write to erp goes through here (ADR-003). Each write is audited (ADR-007)."""

from __future__ import annotations

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from audit import services as audit

from .models import (
    CLOSED_STAGES,
    FundingOpportunity,
    GrantAward,
    Stage,
    StageChange,
    WorkItem,
)

AUDITED_FIELDS = (
    "title",
    "funder_id",
    "program_id",
    "opportunity_type",
    "amount_requested",
    "amount_text",
    "currency",
    "opens_on",
    "opens_note",
    "deadline",
    "deadline_note",
    "link",
    "owner_id",
)


def _snapshot(opp: FundingOpportunity) -> dict:
    return {f: getattr(opp, f) for f in AUDITED_FIELDS}


@transaction.atomic
def create_opportunity(*, user, actor=None, **fields) -> FundingOpportunity:
    stage = fields.pop("stage", Stage.PROSPECT)
    opp = FundingOpportunity(**fields, stage=stage)
    opp.full_clean()
    opp.save()
    StageChange.objects.create(opportunity=opp, from_stage="", to_stage=stage, changed_by=user)
    audit.record(
        actor=actor or user,
        action="opportunity.create",
        target=opp,
        changes={k: str(v) for k, v in _snapshot(opp).items() if v not in (None, "")},
    )
    return opp


@transaction.atomic
def update_opportunity(opp: FundingOpportunity, *, user, **fields) -> FundingOpportunity:
    if "stage" in fields:
        raise ValidationError("Use change_stage() to move an opportunity between stages.")
    before = _snapshot(opp)
    for key, value in fields.items():
        setattr(opp, key, value)
    opp.full_clean()
    opp.save()
    changes = audit.diff(before, _snapshot(opp))
    if changes:
        audit.record(actor=user, action="opportunity.update", target=opp, changes=changes)
    return opp


@transaction.atomic
def change_stage(
    opp: FundingOpportunity,
    *,
    user,
    to_stage: str,
    reason: str = "",
    amount_awarded: Decimal | None = None,
    actor=None,
) -> FundingOpportunity:
    if to_stage not in Stage.values:
        raise ValidationError(f"Unknown stage: {to_stage}")
    if to_stage == opp.stage:
        return opp
    if to_stage in (Stage.LOST, Stage.DROPPED) and not reason.strip():
        raise ValidationError("A reason is required to mark an opportunity lost or dropped.")
    if to_stage == Stage.WON and amount_awarded is None:
        raise ValidationError("The awarded amount is required to mark an opportunity won.")
    if opp.stage == Stage.WON:
        raise ValidationError("A won opportunity has an award and cannot change stage.")

    from_stage = opp.stage
    opp.stage = to_stage
    opp.close_reason = reason if to_stage in CLOSED_STAGES else ""
    opp.save(update_fields=["stage", "close_reason", "updated_at"])
    StageChange.objects.create(
        opportunity=opp, from_stage=from_stage, to_stage=to_stage, changed_by=user, reason=reason
    )
    changes = {"stage": f"{from_stage} -> {to_stage}"}
    if to_stage == Stage.WON:
        GrantAward.objects.create(
            opportunity=opp, amount_awarded=amount_awarded, currency=opp.currency
        )
        changes["amount_awarded"] = str(amount_awarded)
    audit.record(
        actor=actor or user, action="opportunity.stage_change", target=opp, changes=changes
    )
    return opp


@transaction.atomic
def create_work_item(*, user, **fields) -> WorkItem:
    item = WorkItem(**fields)
    item.full_clean()
    item.save()
    audit.record(actor=user, action="work_item.create", target=item, changes={"title": item.title})
    return item


@transaction.atomic
def set_work_item_status(item: WorkItem, *, user, status: str) -> WorkItem:
    if status not in WorkItem.Status.values:
        raise ValidationError(f"Unknown status: {status}")
    old = item.status
    item.status = status
    item.save(update_fields=["status"])
    audit.record(
        actor=user, action="work_item.status", target=item, changes={"status": f"{old} -> {status}"}
    )
    return item
