from django.test import TestCase
from django.urls import reverse

from accounts.models import Notification, Organization, User
from challenges.models import Category, Challenge
from .models import Project, Proposal


class ProposalAcceptanceTests(TestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(
            username="resident", password="StrongPass!234", role=User.Role.CITIZEN
        )
        self.university = User.objects.create_user(
            username="researcher",
            password="StrongPass!234",
            role=User.Role.UNIVERSITY,
        )
        self.organization = Organization.objects.create(
            user=self.university,
            name="Research University",
            organization_type=Organization.OrganizationType.UNIVERSITY,
        )
        category = Category.objects.create(name=Category.Name.ENVIRONMENT)
        self.challenge = Challenge.objects.create(
            title="Restore the urban stream",
            description="Test challenge details.",
            category=category,
            location="Riverside",
            status=Challenge.Status.APPROVED,
            created_by=self.citizen,
        )
        self.proposal = Proposal.objects.create(
            challenge=self.challenge,
            proposer=self.university,
            summary="Stream restoration pilot",
            approach="Test the water and organize local cleanup.",
            timeline="Six months",
        )

    def test_accepting_proposal_creates_project_and_notifies_proposer(self):
        self.client.force_login(self.citizen)
        response = self.client.post(
            reverse(
                "collaboration:proposal_decision",
                kwargs={"pk": self.proposal.pk, "decision": "accept"},
            )
        )
        self.proposal.refresh_from_db()
        self.challenge.refresh_from_db()
        project = Project.objects.get(proposal=self.proposal)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.proposal.status, Proposal.Status.ACCEPTED)
        self.assertEqual(project.lead_organization, self.organization)
        self.assertEqual(self.challenge.status, Challenge.Status.IN_PROGRESS)
        self.assertTrue(
            Notification.objects.filter(
                user=self.university, message__icontains="was accepted"
            ).exists()
        )

    def test_project_completion_marks_challenge_solved(self):
        self.client.force_login(self.citizen)
        self.client.post(
            reverse(
                "collaboration:proposal_decision",
                kwargs={"pk": self.proposal.pk, "decision": "accept"},
            )
        )
        project = Project.objects.get(proposal=self.proposal)
        self.client.force_login(self.university)
        url = reverse("collaboration:project_detail", kwargs={"pk": project.pk})

        self.client.post(url, {"action": "activate"})
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.ACTIVE)
        self.assertIsNotNone(project.start_date)

        self.client.post(url, {"action": "complete"})
        project.refresh_from_db()
        self.challenge.refresh_from_db()
        self.assertEqual(project.status, Project.Status.COMPLETED)
        self.assertEqual(self.challenge.status, Challenge.Status.SOLVED)
