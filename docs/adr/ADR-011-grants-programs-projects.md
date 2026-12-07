# ADR-011: Grants, foundation programs and projects

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-004 (contact_id links), ADR-005 (ERP owns these entities)

## Decision
1. **Foundation program (`erp.Program`)**: a permanent mission line (e.g. financial literacy workshops). It does not end.
2. **Project (`erp.Project`)**: time-bound work with dates, tasks and budget. Belongs to exactly one foundation program.
3. **Grant (`erp.Grant`)**: an agreement with a funder, with amount, currency, dates, restriction type and reporting obligations. The funder is a `contact_id` in the `crm` database.
4. **Grant allocation (`erp.GrantAllocation`)**: how much of a grant goes to a program or project. A grant can fund many projects; a project can receive many grants.
5. `services.py` rejects allocations whose total exceeds the grant amount.
6. **`core.Program` is unchanged.** It is the class/curriculum program for the public site, not a foundation program. UI and docs say "foundation program" vs "class program".
7. Later, a project may reference the class programs it delivers.

## Model sketch
```python
class Program(models.Model):
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)


class Project(models.Model):
    program = models.ForeignKey(Program, on_delete=models.PROTECT)
    name = models.CharField(max_length=160)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20)  # planned/active/closed


class Grant(models.Model):
    funder_contact_id = models.PositiveBigIntegerField()  # crm.Contact
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3)
    start_date = models.DateField()
    end_date = models.DateField()
    restriction = models.CharField(max_length=20)  # unrestricted/program/project


class GrantAllocation(models.Model):
    grant = models.ForeignKey(Grant, on_delete=models.PROTECT)
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.PROTECT)
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
```

## Capability assessment
| Capability | Strategic value | Build | Open source | Microsoft | Commercial | Recommended | Reasoning |
|---|---|---|---|---|---|---|---|
| Grants, programs, projects | Very high | Yes | No | SharePoint for documents | No | Build | Core of the mission; impact and cost data are an owned asset |

## Consequences
- Enables Phase 3 questions: remaining balance per grant, restricted fund compliance, cost per project.
