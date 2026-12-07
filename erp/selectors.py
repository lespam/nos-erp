"""Read-only queries for the Funding center."""

from __future__ import annotations

import datetime as dt

from django.db.models import Count, Q, Sum
from django.utils import timezone

from .models import OPEN_STAGES, FundingOpportunity, Stage, WorkItem


def today() -> dt.date:
    return timezone.localdate()


def pipeline_columns():
    qs = FundingOpportunity.objects.select_related("funder", "program", "owner")
    return [
        {"stage": s, "label": Stage(s).label, "items": [o for o in qs if o.stage == s]}
        for s in OPEN_STAGES
    ]


def closed_counts():
    rows = (
        FundingOpportunity.objects.exclude(stage__in=OPEN_STAGES)
        .values("stage")
        .annotate(n=Count("id"))
    )
    return {r["stage"]: r["n"] for r in rows}


def deadlines(days: int = 30):
    """Not-yet-submitted opportunities due in the next `days` days, plus overdue ones."""
    limit = today() + dt.timedelta(days=days)
    return (
        FundingOpportunity.objects.filter(
            stage__in=(Stage.PROSPECT, Stage.APPLYING), deadline__isnull=False
        )
        .filter(deadline__lte=limit)
        .select_related("funder")
        .order_by("deadline")
    )


def missing_program():
    return FundingOpportunity.objects.filter(stage__in=OPEN_STAGES, program__isnull=True)


def open_work_items(user=None):
    qs = WorkItem.objects.exclude(status=WorkItem.Status.DONE).select_related(
        "funding_opportunity", "contact", "project"
    )
    if user is not None:
        qs = qs.filter(Q(owner=user) | Q(owner__isnull=True))
    return qs


def totals():
    open_qs = FundingOpportunity.objects.filter(stage__in=OPEN_STAGES)
    return {
        "open_count": open_qs.count(),
        "open_requested": open_qs.aggregate(s=Sum("amount_requested"))["s"] or 0,
        "won_awarded": FundingOpportunity.objects.filter(stage=Stage.WON).aggregate(
            s=Sum("award__amount_awarded")
        )["s"]
        or 0,
    }
