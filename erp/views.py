from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from crm import services as crm_services
from crm.forms import ActivityForm
from crm.models import Lead

from . import selectors, services
from .forms import OpportunityForm, StageForm, WorkItemForm
from .models import FundingOpportunity, WorkItem


def _back(request, default, **kwargs):
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(default, **kwargs)


def _form_fields(form):
    return {k: v for k, v in form.cleaned_data.items()}


@login_required
def home(request):
    today = selectors.today()
    context = {
        "columns": selectors.pipeline_columns(),
        "closed": selectors.closed_counts(),
        "deadlines": selectors.deadlines(30),
        "missing_program": selectors.missing_program(),
        "leads_due": Lead.objects.filter(status=Lead.Status.OPEN, review_by__lte=today),
        "work_items": selectors.open_work_items()[:8],
        "totals": selectors.totals(),
        "today": today,
    }
    return render(request, "erp/home.html", context)


@login_required
def opportunity_detail(request, pk):
    opp = get_object_or_404(
        FundingOpportunity.objects.select_related("funder", "program", "owner"), pk=pk
    )
    activity_form = ActivityForm(
        initial={"date": timezone.localdate(), "contact": opp.funder_id, "activity_type": "note"}
    )
    return render(
        request,
        "erp/opportunity_detail.html",
        {
            "opp": opp,
            "stage_form": StageForm(initial={"to_stage": opp.stage}),
            "activity_form": activity_form,
            "work_form": WorkItemForm(),
            "history": opp.stage_changes.select_related("changed_by"),
            "activities": opp.activities.select_related("contact", "owner"),
            "work_items": opp.work_items.select_related("owner"),
            "award": getattr(opp, "award", None),
        },
    )


@login_required
def opportunity_new(request):
    form = OpportunityForm(request.POST or None, initial={"owner": request.user})
    if request.method == "POST" and form.is_valid():
        opp = services.create_opportunity(user=request.user, **_form_fields(form))
        messages.success(request, "Opportunity created.")
        return redirect("opportunity", pk=opp.pk)
    return render(request, "erp/opportunity_form.html", {"form": form, "opp": None})


@login_required
def opportunity_edit(request, pk):
    opp = get_object_or_404(FundingOpportunity, pk=pk)
    form = OpportunityForm(request.POST or None, instance=FundingOpportunity.objects.get(pk=pk))
    if request.method == "POST" and form.is_valid():
        services.update_opportunity(opp, user=request.user, **_form_fields(form))
        messages.success(request, "Saved.")
        return redirect("opportunity", pk=opp.pk)
    return render(request, "erp/opportunity_form.html", {"form": form, "opp": opp})


@login_required
@require_POST
def opportunity_stage(request, pk):
    opp = get_object_or_404(FundingOpportunity, pk=pk)
    form = StageForm(request.POST)
    if form.is_valid():
        try:
            services.change_stage(
                opp,
                user=request.user,
                to_stage=form.cleaned_data["to_stage"],
                reason=form.cleaned_data["reason"],
                amount_awarded=form.cleaned_data["amount_awarded"],
            )
            messages.success(request, f"Stage: {opp.get_stage_display()}.")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return _back(request, "opportunity", pk=pk)


@login_required
@require_POST
def opportunity_activity(request, pk):
    opp = get_object_or_404(FundingOpportunity, pk=pk)
    form = ActivityForm(request.POST)
    if form.is_valid():
        data = _form_fields(form)
        crm_services.log_activity(
            user=request.user,
            contact=data.pop("contact"),
            opportunity=opp,
            next_step=data.pop("next_step"),
            next_step_due=data.pop("next_step_due"),
            **data,
        )
        messages.success(request, "Activity logged.")
    else:
        messages.error(request, "Check the activity form: subject, date and contact are required.")
    return redirect("opportunity", pk=pk)


@login_required
@require_POST
def opportunity_work_item(request, pk):
    opp = get_object_or_404(FundingOpportunity, pk=pk)
    form = WorkItemForm(request.POST)
    if form.is_valid():
        services.create_work_item(
            user=request.user, funding_opportunity=opp, contact=opp.funder, **_form_fields(form)
        )
        messages.success(request, "Task added.")
    return redirect("opportunity", pk=pk)


@login_required
def tasks(request):
    items = WorkItem.objects.select_related("funding_opportunity", "contact", "project", "owner")
    return render(
        request,
        "erp/tasks.html",
        {
            "open_items": items.exclude(status=WorkItem.Status.DONE),
            "done_items": items.filter(status=WorkItem.Status.DONE)[:20],
            "today": selectors.today(),
        },
    )


@login_required
@require_POST
def work_item_status(request, pk):
    item = get_object_or_404(WorkItem, pk=pk)
    services.set_work_item_status(item, user=request.user, status=request.POST.get("status", ""))
    return _back(request, "tasks")
