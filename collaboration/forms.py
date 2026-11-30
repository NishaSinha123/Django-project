from django import forms

from .models import Milestone, PartnershipRequest, ProjectUpdate, Proposal


class ProposalForm(forms.ModelForm):
    class Meta:
        model = Proposal
        fields = ("summary", "approach", "timeline", "resources_needed")
        widgets = {
            "approach": forms.Textarea(attrs={"rows": 5}),
            "resources_needed": forms.Textarea(attrs={"rows": 3}),
        }


class ProjectUpdateForm(forms.ModelForm):
    class Meta:
        model = ProjectUpdate
        fields = ("body", "attachment")
        widgets = {"body": forms.Textarea(attrs={"rows": 3})}


class PartnershipRequestForm(forms.ModelForm):
    class Meta:
        model = PartnershipRequest
        fields = ("message", "resources_offered")
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}


class MilestoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ("title", "due_date")
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
