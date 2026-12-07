from typing import cast

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.views.generic import TemplateView

from accounts.models import Organization, User
from challenges.models import Category, Challenge
from collaboration.models import Project, Proposal


class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        public_statuses = [
            Challenge.Status.APPROVED,
            Challenge.Status.IN_PROGRESS,
            Challenge.Status.SOLVED,
        ]
        context["featured_challenges"] = Challenge.objects.filter(
            status__in=public_statuses
        ).annotate(vote_count=Count("upvotes")).select_related("category").prefetch_related(
            "upvotes"
        ).order_by("-vote_count", "-created_at")[:3]
        context["active_projects"] = Project.objects.filter(
            status__in=[Project.Status.PLANNING, Project.Status.ACTIVE]
        ).count()
        context["organization_count"] = Organization.objects.filter(verified=True).count()
        context["solved_count"] = Challenge.objects.filter(status=Challenge.Status.SOLVED).count()
        return context


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = cast(User, self.request.user)
        role_templates: dict[str, str] = {
            User.Role.CITIZEN.value: "dashboard/citizen.html",
            User.Role.UNIVERSITY.value: "dashboard/university.html",
            User.Role.INDUSTRY.value: "dashboard/industry.html",
            User.Role.MODERATOR.value: "dashboard/moderator.html",
        }
        context["role_template"] = role_templates.get(
            user.role, "dashboard/citizen.html"
        )
        context["category_counts"] = Category.objects.annotate(
            challenge_count=Count("challenges")
        ).order_by("name")
        context["status_counts"] = Challenge.objects.values("status").annotate(
            total=Count("id")
        ).order_by("status")
        context["top_challenges"] = Challenge.objects.filter(
            status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS, Challenge.Status.SOLVED]
        ).annotate(vote_count=Count("upvotes")).select_related("category").order_by(
            "-vote_count", "-created_at"
        )[:5]
        context["active_projects"] = Project.objects.filter(
            status__in=[Project.Status.PLANNING, Project.Status.ACTIVE]
        ).select_related("challenge", "lead_organization")[:8]
        context["partner_count"] = Organization.objects.filter(
            partnered_projects__isnull=False
        ).distinct().count()
        context["project_count"] = Project.objects.count()
        context["challenge_count"] = Challenge.objects.count()
        context["pending_challenges"] = Challenge.objects.filter(
            status=Challenge.Status.PENDING
        ).select_related("category", "created_by")[:10]
        context["my_proposals"] = Proposal.objects.filter(proposer=user).select_related(
            "challenge"
        )[:8]
        context["received_proposals"] = Proposal.objects.filter(
            challenge__created_by=user
        ).select_related("challenge", "proposer")[:8]
        context["my_projects"] = Project.objects.filter(members=user).select_related(
            "challenge", "lead_organization"
        )[:8]
        context["my_challenges"] = Challenge.objects.filter(created_by=user).select_related(
            "category"
        ).prefetch_related("proposals")[:8]
        return context
