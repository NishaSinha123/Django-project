from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, FormView, ListView

from .forms import OrganizationForm, ProfileForm, RegistrationForm, UserEditForm
from .models import Notification, Organization, Profile, User


class RegisterView(CreateView):
    form_class = RegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("dashboard:home")

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.get_or_create(user=self.object)
        login(self.request, self.object)
        return response


class CivicLoginView(LoginView):
    template_name = "accounts/login.html"


class CivicLogoutView(LogoutView):
    pass


class ProfileEditView(FormView):
    template_name = "accounts/profile.html"
    form_class = UserEditForm
    success_url = reverse_lazy("accounts:profile")

    def get_form(self, form_class=None):
        return (form_class or self.form_class)(
            self.request.POST or None, instance=self.request.user
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["profile_form"] = kwargs.get("profile_form") or ProfileForm(
            self.request.POST or None, instance=Profile.objects.get_or_create(user=user)[0]
        )
        if user.role in (User.Role.UNIVERSITY, User.Role.INDUSTRY):
            organization = Organization.objects.filter(user=user).first()
            context["organization_form"] = kwargs.get("organization_form") or OrganizationForm(
                self.request.POST or None, instance=organization
            )
            context["organization"] = organization
        return context

    def post(self, request, *args, **kwargs):
        user_form = self.get_form()
        profile = Profile.objects.get_or_create(user=request.user)[0]
        profile_form = ProfileForm(request.POST, instance=profile)
        organization_form = None
        if request.user.role in (User.Role.UNIVERSITY, User.Role.INDUSTRY):
            org = Organization.objects.filter(user=request.user).first()
            organization_form = OrganizationForm(
                request.POST, request.FILES, instance=org
            )
        forms = [user_form, profile_form]
        if organization_form:
            forms.append(organization_form)
        validity = [form.is_valid() for form in forms]
        valid = all(validity)
        if valid:
            user_form.save()
            profile_form.save()
            if organization_form:
                organization = organization_form.save(commit=False)
                organization.user = request.user
                if not organization.pk:
                    organization.verified = False
                organization.save()
            messages.success(request, "Your profile has been updated.")
            return redirect(self.success_url)
        return self.render_to_response(
            self.get_context_data(
                form=user_form,
                profile_form=profile_form,
                organization_form=organization_form,
            )
        )


class NotificationListView(ListView):
    model = Notification
    template_name = "accounts/notifications.html"
    context_object_name = "notifications"
    paginate_by = 20

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    def get(self, request, *args, **kwargs):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return super().get(request, *args, **kwargs)
