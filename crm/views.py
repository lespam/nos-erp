from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .forms import CloseLeadForm, ContactForm, LeadEditForm, LeadForm, QualifyForm
from .models import Contact, Lead


@login_required
def leads(request):
    services.expire_overdue_leads(user=request.user, today=timezone.localdate())
    form = LeadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        services.create_lead(user=request.user, **form.cleaned_data)
        messages.success(request, "Lead captured.")
        return redirect("leads")
    return render(
        request,
        "crm/leads.html",
        {
            "form": form,
            "open_leads": Lead.objects.filter(status=Lead.Status.OPEN).select_related(
                "target_contact"
            ),
            "closed_leads": Lead.objects.filter(
                status__in=[Lead.Status.QUALIFIED, Lead.Status.DROPPED, Lead.Status.EXPIRED]
            ).order_by("-created_at")[:20],
            "archived_count": Lead.objects.filter(status=Lead.Status.ARCHIVED).count(),
            "show_archived": request.GET.get("archived") == "1",
            "archived_leads": Lead.objects.filter(status=Lead.Status.ARCHIVED)
            if request.GET.get("archived") == "1"
            else [],
            "qualify_form": QualifyForm(),
            "close_form": CloseLeadForm(),
            "today": timezone.localdate(),
        },
    )


@login_required
@require_POST
def lead_qualify(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    form = QualifyForm(request.POST)
    if form.is_valid():
        try:
            opp = services.qualify_lead(lead, user=request.user, **form.cleaned_data)
            messages.success(request, "Lead qualified: opportunity created.")
            return redirect("opportunity", pk=opp.pk)
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return redirect("leads")


@login_required
@require_POST
def lead_close(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    form = CloseLeadForm(request.POST)
    if form.is_valid():
        services.close_lead(lead, user=request.user, **form.cleaned_data)
        messages.success(request, "Lead closed.")
    else:
        messages.error(request, "A reason is required to close a lead.")
    return redirect("leads")


@login_required
def lead_edit(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    form = LeadEditForm(request.POST or None, instance=lead)
    if request.method == "POST" and form.is_valid():
        try:
            # the ModelForm already mutated `lead` in memory; the service needs the stored state
            services.update_lead(Lead.objects.get(pk=pk), user=request.user, **form.cleaned_data)
            messages.success(request, "Lead updated.")
            return redirect("leads")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return render(request, "crm/lead_form.html", {"form": form, "lead": lead})


@login_required
@require_POST
def lead_archive(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    try:
        services.archive_lead(lead, user=request.user)
        messages.success(request, "Lead archived.")
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    return redirect("leads")


@login_required
def contacts(request):
    q = request.GET.get("q", "").strip()
    qs = Contact.objects.active()
    if q:
        qs = qs.filter(organization_name__icontains=q) | qs.filter(last_name__icontains=q)
    return render(request, "crm/contacts.html", {"contacts": qs, "q": q})


@login_required
def contact_detail(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    return render(
        request,
        "crm/contact_detail.html",
        {
            "contact": contact,
            "opportunities": contact.opportunities.all(),
            "activities": contact.activities.select_related("owner"),
            "work_items": contact.work_items.all(),
        },
    )


@login_required
def contact_new(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        contact = services.create_contact(user=request.user, **form.cleaned_data)
        return redirect("contact", pk=contact.pk)
    return render(request, "crm/contact_form.html", {"form": form})
