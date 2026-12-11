"""Schema `crm`: every record with personal data lives here (ADR-005)."""

from django.conf import settings
from django.db import models


class ContactQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False, merged_into__isnull=True)


class Contact(models.Model):
    class Type(models.TextChoices):
        PERSON = "person", "Person"
        ORGANIZATION = "organization", "Organization"

    class OrgType(models.TextChoices):
        FOUNDATION = "foundation", "Foundation"
        GOVERNMENT = "government", "Government"
        COMPANY = "company", "Company"
        FAITH = "faith", "Faith community"
        SCHOOL = "school", "School"
        OTHER = "other", "Other"

    contact_type = models.CharField(max_length=20, choices=Type.choices, default=Type.ORGANIZATION)
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    organization_name = models.CharField(max_length=200, blank=True)
    organization_type = models.CharField(max_length=20, choices=OrgType.choices, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    website = models.URLField(max_length=500, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    merged_into = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    objects = ContactQuerySet.as_manager()

    class Meta:
        ordering = ["organization_name", "last_name", "first_name"]

    @property
    def display_name(self) -> str:
        if self.contact_type == self.Type.ORGANIZATION:
            return self.organization_name or "(unnamed organization)"
        return f"{self.first_name} {self.last_name}".strip() or "(unnamed person)"

    def __str__(self):
        return self.display_name


class Relationship(models.Model):
    person = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="roles")
    organization = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="people")
    role = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)


class Lead(models.Model):
    class Source(models.TextChoices):
        IDEA = "idea", "Team idea"
        PURCHASED_LIST = "purchased_list", "Purchased list"
        REFERRAL = "referral", "Referral"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        QUALIFIED = "qualified", "Qualified"
        DROPPED = "dropped", "Dropped"
        EXPIRED = "expired", "Expired"
        ARCHIVED = "archived", "Archived"

    source = models.CharField(max_length=20, choices=Source.choices, default=Source.IDEA)
    source_list = models.CharField(max_length=200, blank=True)
    license_terms = models.CharField(max_length=200, blank=True)
    target_contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.PROTECT, related_name="leads"
    )
    target_name = models.CharField(max_length=200, blank=True)
    description = models.TextField()
    proposed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    review_by = models.DateField(null=True, blank=True)
    close_reason = models.CharField(max_length=300, blank=True)
    opportunity = models.ForeignKey(
        "erp.FundingOpportunity", null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    archived_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["review_by", "-created_at"]

    @property
    def label(self) -> str:
        if self.target_contact_id:
            return self.target_contact.display_name
        return self.target_name or self.description[:60]

    def __str__(self):
        return self.label


class Activity(models.Model):
    """Calls, meetings, emails and notes. Tasks live in erp.WorkItem."""

    class Type(models.TextChoices):
        CALL = "call", "Call"
        MEETING = "meeting", "Meeting"
        EMAIL = "email", "Email"
        NOTE = "note", "Note"

    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        DONE = "done", "Done"
        CANCELLED = "cancelled", "Cancelled"

    activity_type = models.CharField(max_length=20, choices=Type.choices, default=Type.NOTE)
    subject = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DONE)
    date = models.DateField()
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="activities")
    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.PROTECT, related_name="activities"
    )
    opportunity = models.ForeignKey(
        "erp.FundingOpportunity",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="activities",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name_plural = "activities"

    def __str__(self):
        return self.subject
