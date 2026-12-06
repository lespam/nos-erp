"""Single audit model (ADR-007): INSERT-only, no personal values."""

from django.db import models


class ImmutableError(Exception):
    pass


class AuditQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise ImmutableError("audit_event is INSERT-only")

    def delete(self):
        raise ImmutableError("audit_event is INSERT-only")


class AuditEvent(models.Model):
    actor = models.CharField(max_length=80)  # "user:alice", "agent:importer"
    on_behalf_of = models.CharField(max_length=80, blank=True)
    action = models.CharField(max_length=80)  # "opportunity.stage_change"
    target = models.CharField(max_length=120)  # "erp.FundingOpportunity#12"
    changes = models.JSONField(default=dict, blank=True)
    request_id = models.CharField(max_length=36, blank=True)
    at = models.DateTimeField(auto_now_add=True)

    objects = AuditQuerySet.as_manager()

    class Meta:
        db_table = "audit_event"
        ordering = ["-at", "-id"]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ImmutableError("audit_event is INSERT-only")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ImmutableError("audit_event is INSERT-only")

    def __str__(self):
        return f"{self.at:%Y-%m-%d %H:%M} {self.actor} {self.action} {self.target}"
