"""Schema `erp`: pipeline, programs, projects, awards. No emails, phones or notes."""

from django.conf import settings
from django.db import models


class Program(models.Model):
    """Foundation program: a permanent mission line (ADR-011)."""

    name = models.CharField(max_length=120, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        ACTIVE = "active", "Active"
        CLOSED = "closed", "Closed"

    program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name="projects")
    name = models.CharField(max_length=160)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)

    def __str__(self):
        return self.name


class Stage(models.TextChoices):
    PROSPECT = "prospect", "Prospect"
    APPLYING = "applying", "Applying"
    SUBMITTED = "submitted", "Submitted"
    WON = "won", "Won"
    LOST = "lost", "Lost"
    DROPPED = "dropped", "Dropped"


OPEN_STAGES = (Stage.PROSPECT, Stage.APPLYING, Stage.SUBMITTED)
CLOSED_STAGES = (Stage.WON, Stage.LOST, Stage.DROPPED)


class FundingOpportunity(models.Model):
    """One record from prospect to won or lost (option D)."""

    class Type(models.TextChoices):
        GRANT = "grant", "Grant"
        EVENT = "event", "Event"
        CORPORATE = "corporate", "Corporate partnership"
        INDIVIDUAL = "individual", "Individual ask"
        OTHER = "other", "Other"

    funder = models.ForeignKey(
        "crm.Contact", null=True, blank=True, on_delete=models.PROTECT, related_name="opportunities"
    )
    program = models.ForeignKey(
        Program, null=True, blank=True, on_delete=models.PROTECT, related_name="opportunities"
    )
    opportunity_type = models.CharField(max_length=20, choices=Type.choices, default=Type.GRANT)
    title = models.CharField(max_length=250)
    amount_requested = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    amount_text = models.CharField(
        max_length=80, blank=True, help_text='As the funder states it, e.g. "Up to $500"'
    )
    currency = models.CharField(max_length=3, default="USD")
    opens_on = models.DateField(null=True, blank=True)
    opens_note = models.CharField(max_length=200, blank=True, help_text='e.g. "now", "Feb 2027"')
    deadline = models.DateField(null=True, blank=True)
    deadline_note = models.CharField(max_length=200, blank=True, help_text='e.g. "TBD"')
    description = models.TextField(blank=True)
    link = models.URLField(max_length=500, blank=True)
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.PROSPECT)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    close_reason = models.CharField(max_length=300, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name_plural = "funding opportunities"

    @property
    def is_open(self) -> bool:
        return self.stage in OPEN_STAGES

    def __str__(self):
        return self.title


class StageChange(models.Model):
    opportunity = models.ForeignKey(
        FundingOpportunity, on_delete=models.PROTECT, related_name="stage_changes"
    )
    from_stage = models.CharField(max_length=20, choices=Stage.choices, blank=True)
    to_stage = models.CharField(max_length=20, choices=Stage.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    changed_at = models.DateTimeField(auto_now_add=True)
    reason = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-changed_at", "-id"]


class GrantAward(models.Model):
    """The signed agreement, created only when an opportunity is won."""

    class Restriction(models.TextChoices):
        UNRESTRICTED = "unrestricted", "Unrestricted"
        PROGRAM = "program", "Program"
        PROJECT = "project", "Project"

    opportunity = models.OneToOneField(
        FundingOpportunity, on_delete=models.PROTECT, related_name="award"
    )
    amount_awarded = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    restriction = models.CharField(
        max_length=20, choices=Restriction.choices, default=Restriction.UNRESTRICTED
    )
    reporting_obligations = models.TextField(blank=True)


class WorkItem(models.Model):
    """A task. Tasks live only here (shared with the Projects hub)."""

    class Status(models.TextChoices):
        TODO = "todo", "To do"
        DOING = "doing", "In progress"
        DONE = "done", "Done"

    title = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)
    due_date = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    project = models.ForeignKey(
        Project, null=True, blank=True, on_delete=models.PROTECT, related_name="work_items"
    )
    contact = models.ForeignKey(
        "crm.Contact", null=True, blank=True, on_delete=models.PROTECT, related_name="work_items"
    )
    funding_opportunity = models.ForeignKey(
        FundingOpportunity,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="work_items",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "due_date", "id"]

    def __str__(self):
        return self.title
