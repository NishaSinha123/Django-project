from rest_framework.test import APITestCase

from accounts.models import Organization, User
from challenges.models import Category, Challenge
from collaboration.models import Proposal


class ApiWritePermissionTests(APITestCase):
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
        self.category = Category.objects.create(name=Category.Name.HEALTH)
        self.challenge = Challenge.objects.create(
            title="Improve local care",
            description="A test challenge.",
            category=self.category,
            location="North District",
            status=Challenge.Status.APPROVED,
            created_by=self.citizen,
        )

    def test_authenticated_challenge_create_is_pending(self):
        self.client.force_authenticate(self.citizen)
        response = self.client.post(
            "/api/challenges/",
            {
                "title": "Expand local clinic hours",
                "description": "Residents need more accessible appointments.",
                "category": self.category.pk,
                "location": "West Ward",
                "impact_level": "high",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], Challenge.Status.PENDING)

    def test_only_project_lead_can_update_project(self):
        proposal = Proposal.objects.create(
            challenge=self.challenge,
            proposer=self.university,
            summary="Care access research",
            approach="Assess local appointment availability.",
            timeline="Three months",
            status=Proposal.Status.ACCEPTED,
        )
        self.client.force_authenticate(self.university)
        created = self.client.post(
            "/api/projects/", {"proposal_id": proposal.pk}, format="json"
        )
        self.assertEqual(created.status_code, 201)

        self.client.force_authenticate(self.citizen)
        response = self.client.patch(
            f"/api/projects/{created.data['id']}/",
            {"end_date": "2027-01-01"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
