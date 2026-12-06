from django import forms

from .models import FundingOpportunity, Stage, WorkItem


class DateInput(forms.DateInput):
    input_type = "date"


class OpportunityForm(forms.ModelForm):
    class Meta:
        model = FundingOpportunity
        fields = [
            "title",
            "funder",
            "program",
            "opportunity_type",
            "amount_text",
            "amount_requested",
            "currency",
            "opens_on",
            "opens_note",
            "deadline",
            "deadline_note",
            "description",
            "link",
            "owner",
        ]
        widgets = {
            "opens_on": DateInput(),
            "deadline": DateInput(),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class StageForm(forms.Form):
    to_stage = forms.ChoiceField(choices=Stage.choices)
    reason = forms.CharField(required=False, max_length=300)
    amount_awarded = forms.DecimalField(required=False, max_digits=12, decimal_places=2)


class WorkItemForm(forms.ModelForm):
    class Meta:
        model = WorkItem
        fields = ["title", "due_date", "owner"]
        widgets = {"due_date": DateInput()}
