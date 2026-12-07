from django.test import TestCase
from django.urls import reverse

from accounts.models import Organization, User
from challenges.models import Category, Challenge
from collaboration.models import Project, Proposal


class DashboardTests(TestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(
            username="resident",
            password="StrongPass!234",
            role=User.Role.CITIZEN,
        )
        self.category = Category.objects.create(name=Category.Name.ENVIRONMENT)

    def create_challenge(self, **kwargs):
        return Challenge.objects.create(
            title="Restore the urban stream",
            description="Test challenge details.",
            category=self.category,
            location="Riverside",
            status=Challenge.Status.APPROVED,
            created_by=self.citizen,
            **kwargs,
        )

    def test_home_displays_active_project_count(self):
        challenge = self.create_challenge()
        university = User.objects.create_user(
            username="researcher",
            password="StrongPass!234",
            role=User.Role.UNIVERSITY,
        )
        organization = Organization.objects.create(
            user=university,
            name="Research University",
            organization_type=Organization.OrganizationType.UNIVERSITY,
        )
        proposal = Proposal.objects.create(
            challenge=challenge,
            proposer=university,
            summary="Stream restoration pilot",
            approach="Test the water and organize local cleanup.",
            timeline="Six months",
        )
        Project.objects.create(
            challenge=challenge,
            proposal=proposal,
            lead_organization=organization,
            status=Project.Status.ACTIVE,
        )

        response = self.client.get(reverse("home"))

        self.assertContains(
            response,
            '<span class="stat-number">1</span><span>Active projects</span>',
            html=False,
        )

    def test_citizen_dashboard_shows_empty_state_when_challenge_has_no_proposals(self):
        self.create_challenge()
        self.client.force_login(self.citizen)

        response = self.client.get(reverse("dashboard:home"))

        self.assertContains(
            response,
            "When organizations respond to your challenges, their proposals will appear here.",
        )

    def test_citizen_dashboard_lists_proposals_received_on_their_challenges(self):
        challenge = self.create_challenge()
        university = User.objects.create_user(
            username="researcher",
            password="StrongPass!234",
            role=User.Role.UNIVERSITY,
        )
        proposal = Proposal.objects.create(
            challenge=challenge,
            proposer=university,
            summary="Stream restoration pilot",
            approach="Test the water and organize local cleanup.",
            timeline="Six months",
        )
        self.client.force_login(self.citizen)

        response = self.client.get(reverse("dashboard:home"))

        self.assertContains(response, proposal.summary)
        self.assertContains(response, "Proposals on your challenges")
        self.assertNotContains(response, "When organizations respond to your challenges")
