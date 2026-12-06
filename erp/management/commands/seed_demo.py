"""Fictional demo data for screenshots and tests. No real organizations or people."""

import datetime as dt
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from crm import services as crm
from erp import services as erp
from erp.models import Program, Stage


class Command(BaseCommand):
    help = "Load fictional demo data (safe to publish)."

    def handle(self, *args, **opts):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="demo")
        if created:
            user.set_password("demo")
            user.is_staff = user.is_superuser = True
            user.save()
        today = timezone.localdate()
        literacy, _ = Program.objects.get_or_create(name="Financial literacy workshops")
        Program.objects.get_or_create(name="Youth savings clubs")

        rows = [
            (
                "Example Community Foundation — Small Grants",
                "Up to $2,500",
                2500,
                today + dt.timedelta(days=5),
                Stage.APPLYING,
            ),
            (
                "Sample Credit Union — Financial Education Fund",
                "$5,000",
                5000,
                today + dt.timedelta(days=21),
                Stage.PROSPECT,
            ),
            (
                "Placeholder Bank Foundation — Community Impact",
                "$2,000-$10,000",
                10000,
                None,
                Stage.PROSPECT,
            ),
            (
                "Fictional Family Trust — Seed Grant",
                "$1,000",
                1000,
                today - dt.timedelta(days=10),
                Stage.SUBMITTED,
            ),
        ]
        for i, (title, amount_text, amount, deadline, stage) in enumerate(rows, start=1):
            name = title.split(" — ")[0]
            funder, _ = crm.get_or_create_organization(user=user, name=name)
            opp = erp.create_opportunity(
                user=user,
                title=title,
                funder=funder,
                program=literacy,
                amount_text=amount_text,
                amount_requested=Decimal(amount),
                deadline=deadline,
                deadline_note="" if deadline else "TBD",
                opens_note="now",
                description=f"{amount_text}; fictional opportunity for the demo.",
                link="https://example.org/apply",
                owner=user,
                sort_order=i,
            )
            if stage != Stage.PROSPECT:
                erp.change_stage(opp, user=user, to_stage=stage)
        crm.create_lead(
            user=user,
            description="Ask the Rotary club about a sponsor table",
            target_name="Example Rotary Club",
            review_by=today,
        )
        self.stdout.write(self.style.SUCCESS("Demo data loaded. Sign in as demo / demo."))
