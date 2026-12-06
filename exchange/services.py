"""Import/export services. Exports are audited (ADR-007: exports are logged)."""

from __future__ import annotations

from dataclasses import dataclass, field

from django.db import transaction

from audit import services as audit
from crm import services as crm_services
from erp import services as erp_services
from erp.models import FundingOpportunity, Stage

from . import grezzia_xlsx


@dataclass
class ImportResult:
    created: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)


def export_tracker(*, user) -> bytes:
    opps = FundingOpportunity.objects.order_by("sort_order", "id")
    data = grezzia_xlsx.build_workbook(opps)
    audit.record(
        actor=user,
        action="export.grants_tracker_xlsx",
        target="erp.FundingOpportunity#*",
        changes={"rows": opps.count()},
    )
    return data


@transaction.atomic
def import_tracker(data: bytes, *, user) -> ImportResult:
    rows = grezzia_xlsx.read_workbook(data)
    result = ImportResult()
    actor = f"agent:tracker-import on behalf of user:{user.get_username()}"
    for position, row in enumerate(rows, start=1):
        funder, _ = crm_services.get_or_create_organization(
            user=user, name=row.funder_name, actor=actor
        )
        fields = dict(
            title=row.title,
            funder=funder,
            amount_text=row.amount_text,
            amount_requested=row.amount_requested,
            opens_on=row.opens_on,
            opens_note=row.opens_note,
            deadline=row.deadline,
            deadline_note=row.deadline_note,
            description=row.description,
            link=row.link,
            sort_order=position,
        )
        existing = FundingOpportunity.objects.filter(title__iexact=row.title).first()
        if existing is None:
            erp_services.create_opportunity(
                user=user, actor=actor, stage=row.stage, owner=user, **fields
            )
            result.created.append(row.title)
            continue
        before = FundingOpportunity.objects.get(pk=existing.pk)
        erp_services.update_opportunity(existing, user=user, **fields)
        stage_changed = _sync_stage(existing, row, user=user, actor=actor)
        if stage_changed or _changed(before, existing):
            result.updated.append(row.title)
        else:
            result.unchanged.append(row.title)
    audit.record(
        actor=actor,
        action="import.grants_tracker_xlsx",
        target="erp.FundingOpportunity#*",
        changes={k: len(v) for k, v in vars(result).items()},
    )
    return result


def _sync_stage(opp: FundingOpportunity, row, *, user, actor) -> bool:
    """Move the stage only when the tracker status really differs from the ERP stage."""
    if grezzia_xlsx.STAGE_TO_STATUS[opp.stage] == row.status or opp.stage == Stage.WON:
        return False
    reason = "Marked Skipped in the grants tracker" if row.stage == Stage.DROPPED else ""
    erp_services.change_stage(opp, user=user, to_stage=row.stage, reason=reason, actor=actor)
    return True


def _changed(a, b) -> bool:
    return any(
        getattr(a, f) != getattr(b, f)
        for f in erp_services.AUDITED_FIELDS + ("description", "sort_order")
    )
