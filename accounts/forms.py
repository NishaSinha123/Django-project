from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Organization, Profile, User


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=(
            (User.Role.CITIZEN, "Citizen"),
            (User.Role.UNIVERSITY, "University"),
            (User.Role.INDUSTRY, "Industry"),
        )
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name", "role")


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("bio", "location")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}


class OrganizationForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ("name", "organization_type", "description", "website", "logo")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
