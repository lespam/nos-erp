from django import forms

from erp.models import Program

from .models import Activity, Contact, Lead


class DateInput(forms.DateInput):
    input_type = "date"


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = [
            "contact_type",
            "organization_name",
            "organization_type",
            "first_name",
            "last_name",
            "email",
            "phone",
            "website",
            "notes",
        ]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ["description", "target_name", "source", "review_by"]
        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 2, "placeholder": "Idea, referral or name from a list..."}
            ),
            "review_by": DateInput(),
        }
        labels = {"target_name": "Funder (if known)"}


class LeadEditForm(LeadForm):
    class Meta(LeadForm.Meta):
        fields = ["description", "target_name", "source", "source_list", "review_by"]


class QualifyForm(forms.Form):
    title = forms.CharField(max_length=250)
    program = forms.ModelChoiceField(
        queryset=Program.objects.filter(is_active=True), required=False
    )


class CloseLeadForm(forms.Form):
    status = forms.ChoiceField(choices=[("dropped", "Dropped"), ("expired", "Expired")])
    reason = forms.CharField(max_length=300)


class ActivityForm(forms.ModelForm):
    next_step = forms.CharField(
        required=False, max_length=200, help_text="Creates a task linked to this record"
    )
    next_step_due = forms.DateField(required=False, widget=DateInput())

    class Meta:
        model = Activity
        fields = ["activity_type", "subject", "details", "date", "contact"]
        widgets = {"date": DateInput(), "details": forms.Textarea(attrs={"rows": 2})}
