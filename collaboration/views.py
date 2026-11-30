from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DetailView

from accounts.models import Organization, User
from challenges.models import Challenge
from .forms import MilestoneForm, PartnershipRequestForm, ProjectUpdateForm, ProposalForm
from .models import Milestone, PartnershipRequest, Project, ProjectUpdate, Proposal


class ProposalCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Proposal
    form_class = ProposalForm
    template_name = "collaboration/proposal_form.html"

    def test_func(self):
        return self.request.user.role in (User.Role.UNIVERSITY, User.Role.INDUSTRY)

    def dispatch(self, request, *args, **kwargs):
        if (
            request.user.is_authenticated
            and request.user.role in (User.Role.UNIVERSITY, User.Role.INDUSTRY)
            and not Organization.objects.filter(user=request.user).exists()
        ):
            messages.error(request, "Complete your organization profile before submitting a proposal.")
            return redirect("accounts:profile")
        return super().dispatch(request, *args, **kwargs)

    def get_challenge(self):
        return get_object_or_404(
            Challenge.objects.filter(status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS]),
            pk=self.kwargs["challenge_pk"],
        )

    def form_valid(self, form):
        form.instance.challenge = self.get_challenge()
        form.instance.proposer = self.request.user
        messages.success(self.request, "Your proposal has been submitted.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("collaboration:proposal_detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["challenge"] = self.get_challenge()
        return context


class ProposalDetailView(LoginRequiredMixin, DetailView):
    model = Proposal
    template_name = "collaboration/proposal_detail.html"
    context_object_name = "proposal"

    def get_queryset(self):
        user = self.request.user
        queryset = Proposal.objects.select_related("challenge", "proposer")
        if user.is_staff or user.role == User.Role.MODERATOR:
            return queryset
        return queryset.filter(
            proposer=user
        ) | queryset.filter(challenge__created_by=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        challenge = self.object.challenge
        context["can_decide"] = (
            self.request.user.is_staff
            or self.request.user.role == User.Role.MODERATOR
            or challenge.created_by_id == self.request.user.pk
        )
        return context


class ProposalDecisionView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, pk, decision):
        proposal = get_object_or_404(
            Proposal.objects.select_related("challenge", "proposer"),
            pk=pk,
            status=Proposal.Status.SUBMITTED,
        )
        challenge = proposal.challenge
        if not (
            request.user.is_staff
            or request.user.role == User.Role.MODERATOR
            or challenge.created_by_id == request.user.pk
        ):
            raise PermissionDenied
        if decision == "accept":
            if challenge.status != Challenge.Status.APPROVED:
                messages.error(request, "Only an approved challenge can receive an accepted proposal.")
                return redirect("collaboration:proposal_detail", pk=pk)
            organization = Organization.objects.filter(user=proposal.proposer).first()
            if organization is None:
                messages.error(request, "The proposer must complete an organization profile first.")
                return redirect("collaboration:proposal_detail", pk=pk)
            project, _ = Project.objects.get_or_create(
                proposal=proposal,
                defaults={
                    "challenge": challenge,
                    "lead_organization": organization,
                    "status": Project.Status.PLANNING,
                },
            )
            proposal.status = Proposal.Status.ACCEPTED
            proposal.save(update_fields=["status"])
            project.members.add(proposal.proposer, challenge.created_by)
            challenge.status = Challenge.Status.IN_PROGRESS
            challenge.save(update_fields=["status"])
            messages.success(request, "Proposal accepted and collaborative project created.")
        elif decision == "reject":
            proposal.status = Proposal.Status.REJECTED
            proposal.save(update_fields=["status"])
            messages.success(request, "Proposal rejected.")
        else:
            return redirect("collaboration:proposal_detail", pk=pk)
        return redirect("collaboration:proposal_detail", pk=pk)


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = "collaboration/project_detail.html"
    context_object_name = "project"

    def get_queryset(self):
        return Project.objects.select_related(
            "challenge", "lead_organization", "lead_organization__user", "proposal"
        ).prefetch_related(
            "members", "partners", "milestones", "updates__author",
            "partnership_requests__organization__user",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        milestones = list(self.object.milestones.all())
        context["milestone_progress"] = (
            round(sum(item.completed for item in milestones) * 100 / len(milestones))
            if milestones
            else 0
        )
        context["update_form"] = ProjectUpdateForm()
        context["partnership_form"] = PartnershipRequestForm()
        context["milestone_form"] = MilestoneForm()
        context["can_manage"] = self.request.user == self.object.lead_organization.user or self.request.user.is_staff
        context["organization"] = Organization.objects.filter(user=self.request.user).first()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        action = request.POST.get("action")
        is_lead = request.user == self.object.lead_organization.user or request.user.is_staff
        if action == "update":
            if not (is_lead or self.object.members.filter(pk=request.user.pk).exists()):
                raise PermissionDenied
            form = ProjectUpdateForm(request.POST, request.FILES)
            if form.is_valid():
                update = form.save(commit=False)
                update.project = self.object
                update.author = request.user
                update.save()
                messages.success(request, "Project update posted.")
                return redirect("collaboration:project_detail", pk=self.object.pk)
            return self.render_to_response(self.get_context_data(update_form=form))
        if action == "partner":
            organization = Organization.objects.filter(user=request.user).first()
            if not organization or organization.organization_type != Organization.OrganizationType.INDUSTRY:
                raise PermissionDenied
            if organization == self.object.lead_organization or self.object.partners.filter(pk=organization.pk).exists():
                messages.info(request, "Your organization is already part of this project.")
                return redirect("collaboration:project_detail", pk=self.object.pk)
            form = PartnershipRequestForm(request.POST)
            if form.is_valid():
                _, created = PartnershipRequest.objects.get_or_create(
                    project=self.object,
                    organization=organization,
                    defaults={
                        "message": form.cleaned_data["message"],
                        "resources_offered": form.cleaned_data["resources_offered"],
                    },
                )
                messages.success(
                    request,
                    "Partnership request sent." if created else "Your organization already has a request.",
                )
                return redirect("collaboration:project_detail", pk=self.object.pk)
            return self.render_to_response(self.get_context_data(partnership_form=form))
        if action == "join":
            self.object.members.add(request.user)
            messages.success(request, "You joined the project team.")
            return redirect("collaboration:project_detail", pk=self.object.pk)
        if action == "milestone" and is_lead:
            form = MilestoneForm(request.POST)
            if form.is_valid():
                milestone = form.save(commit=False)
                milestone.project = self.object
                milestone.save()
                messages.success(request, "Milestone added.")
                return redirect("collaboration:project_detail", pk=self.object.pk)
            return self.render_to_response(self.get_context_data(milestone_form=form))
        if action == "milestone-toggle" and is_lead:
            milestone = get_object_or_404(Milestone, pk=request.POST.get("milestone_id"), project=self.object)
            milestone.completed = not milestone.completed
            milestone.save(update_fields=["completed"])
            return redirect("collaboration:project_detail", pk=self.object.pk)
        if action == "activate" and is_lead and self.object.status == Project.Status.PLANNING:
            self.object.status = Project.Status.ACTIVE
            if not self.object.start_date:
                self.object.start_date = timezone.localdate()
            self.object.save(update_fields=["status", "start_date"])
            messages.success(request, "Project is now active.")
            return redirect("collaboration:project_detail", pk=self.object.pk)
        if action in ("accept-partner", "decline-partner") and is_lead:
            partnership = get_object_or_404(
                PartnershipRequest, pk=request.POST.get("request_id"), project=self.object,
                status=PartnershipRequest.Status.PENDING,
            )
            if action == "accept-partner":
                partnership.status = PartnershipRequest.Status.ACCEPTED
                partnership.save(update_fields=["status"])
                self.object.partners.add(partnership.organization)
            else:
                partnership.status = PartnershipRequest.Status.DECLINED
                partnership.save(update_fields=["status"])
            return redirect("collaboration:project_detail", pk=self.object.pk)
        if action == "complete" and is_lead:
            self.object.status = Project.Status.COMPLETED
            self.object.save(update_fields=["status"])
            challenge = self.object.challenge
            challenge.status = Challenge.Status.SOLVED
            challenge.save(update_fields=["status"])
            messages.success(request, "Project marked complete; the challenge is now solved.")
            return redirect("collaboration:project_detail", pk=self.object.pk)
        raise PermissionDenied
