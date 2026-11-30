from django import forms

from .models import Challenge, Comment


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ("title", "description", "category", "location", "impact_level", "image")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Share a constructive thought"}
            )
        }
