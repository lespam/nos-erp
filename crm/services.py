"""Every write to crm goes through here. Personal values are never audited."""

from __future__ import annotations

import datetime as dt

from django.core.exceptions import ValidationError
from django.db import transaction

from audit import services as audit
from erp import services as erp_services
from erp.models import FundingOpportunity

from .models import Activity, Contact, Lead


def find_organization(name: str) -> Contact | None:
    return (
        Contact.objects.active()
        .filter(contact_type=Contact.Type.ORGANIZATION, organization_name__iexact=name.strip())
        .first()
    )


@transaction.atomic
def get_or_create_organization(*, user, name: str, actor=None, **extra) -> tuple[Contact, bool]:
    existing = find_organization(name)
    if existing:
        return existing, False
    contact = Contact(
        contact_type=Contact.Type.ORGANIZATION,
        organization_name=name.strip(),
        created_by=user,
        **extra,
    )
    contact.full_clean()
    contact.save()
    audit.record(
        actor=actor or user,
        action="contact.create",
        target=contact,
        changes={"organization_name": "", "contact_type": contact.contact_type},
    )
    return contact, True


@transaction.atomic
def create_contact(*, user, **fields) -> Contact:
    contact = Contact(created_by=user, **fields)
    contact.full_clean()
    contact.save()
    audit.record(
        actor=user,
        action="contact.create",
        target=contact,
        changes={k: "" for k in fields},
    )
    return contact


@transaction.atomic
def create_lead(*, user, **fields) -> Lead:
    fields.setdefault("proposed_by", user)
    fields.setdefault("owner", user)
    lead = Lead(**fields)
    lead.full_clean()
    lead.save()
    audit.record(actor=user, action="lead.create", target=lead, changes={"source": lead.source})
    return lead


@transaction.atomic
def qualify_lead(lead: Lead, *, user, title: str, program=None) -> FundingOpportunity:
    if lead.status != Lead.Status.OPEN:
        raise ValidationError("Only open leads can be qualified.")
    funder = lead.target_contact
    if funder is None and lead.target_name:
        funder, _ = get_or_create_organization(user=user, name=lead.target_name)
    opp = erp_services.create_opportunity(
        user=user, title=title, funder=funder, program=program, owner=lead.owner or user
    )
    lead.status = Lead.Status.QUALIFIED
    lead.opportunity = opp
    lead.target_contact = funder
    lead.save(update_fields=["status", "opportunity", "target_contact"])
    audit.record(
        actor=user,
        action="lead.qualify",
        target=lead,
        changes={"status": "open -> qualified", "opportunity": f"erp.FundingOpportunity#{opp.pk}"},
    )
    return opp


@transaction.atomic
def close_lead(lead: Lead, *, user, status: str, reason: str) -> Lead:
    if status not in (Lead.Status.DROPPED, Lead.Status.EXPIRED):
        raise ValidationError("Close a lead as dropped or expired.")
    if not reason.strip():
        raise ValidationError("A close reason is required.")
    old = lead.status
    lead.status = status
    lead.close_reason = reason
    lead.save(update_fields=["status", "close_reason"])
    audit.record(
        actor=user, action="lead.close", target=lead, changes={"status": f"{old} -> {status}"}
    )
    return lead


@transaction.atomic
def log_activity(
    *, user, contact: Contact, next_step: str = "", next_step_due: dt.date | None = None, **fields
) -> Activity:
    activity = Activity(contact=contact, created_by=user, owner=fields.pop("owner", user), **fields)
    activity.full_clean()
    activity.save()
    audit.record(
        actor=user,
        action="activity.create",
        target=activity,
        changes={"activity_type": activity.activity_type, "status": activity.status},
    )
    if next_step.strip():
        erp_services.create_work_item(
            user=user,
            title=next_step.strip(),
            due_date=next_step_due,
            owner=user,
            contact=contact,
            funding_opportunity=activity.opportunity,
        )
    return activity
