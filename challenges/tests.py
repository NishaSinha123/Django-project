from django.test import TestCase
from django.urls import reverse

from accounts.models import Notification, User
from .models import Category, Challenge


class ChallengeWorkflowTests(TestCase):
    def setUp(self):
        self.citizen = User.objects.create_user(
            username="resident", password="StrongPass!234", role=User.Role.CITIZEN
        )
        self.moderator = User.objects.create_user(
            username="moderator",
            password="StrongPass!234",
            role=User.Role.MODERATOR,
        )
        category = Category.objects.create(name=Category.Name.HEALTH)
        self.challenge = Challenge.objects.create(
            title="Improve local health access",
            description="A detailed community challenge.",
            category=category,
            location="North District",
            created_by=self.citizen,
        )

    def test_moderator_approval_notifies_challenge_owner(self):
        self.client.force_login(self.moderator)
        response = self.client.post(
            reverse(
                "challenges:moderate",
                kwargs={"pk": self.challenge.pk, "action": "approve"},
            )
        )
        self.challenge.refresh_from_db()
        self.assertRedirects(
            response, reverse("challenges:detail", kwargs={"pk": self.challenge.pk})
        )
        self.assertEqual(self.challenge.status, Challenge.Status.APPROVED)
        self.assertTrue(
            Notification.objects.filter(
                user=self.citizen, message__icontains="has been approved"
            ).exists()
        )

    def test_upvote_toggle_adds_then_removes_single_vote(self):
        self.challenge.status = Challenge.Status.APPROVED
        self.challenge.save(update_fields=["status"])
        self.client.force_login(self.citizen)
        url = reverse("challenges:upvote", kwargs={"pk": self.challenge.pk})

        first = self.client.post(url)
        second = self.client.post(url)

        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json(), {"upvoted": True, "count": 1})
        self.assertEqual(second.json(), {"upvoted": False, "count": 0})
