from django.test import TestCase
from django.urls import reverse

from .forms import RegistrationForm
from .models import User


class UserRoleTests(TestCase):
    def test_registration_cannot_assign_moderator_role(self):
        form = RegistrationForm(
            data={
                "username": "untrusted",
                "email": "untrusted@example.com",
                "role": User.Role.MODERATOR,
                "password1": "StrongPass!234",
                "password2": "StrongPass!234",
            }
        )
        self.assertFalse(form.is_valid())

    def test_citizen_cannot_open_proposal_submission(self):
        citizen = User.objects.create_user(
            username="resident", password="StrongPass!234", role=User.Role.CITIZEN
        )
        self.client.force_login(citizen)
        response = self.client.get(
            reverse("collaboration:proposal_create", kwargs={"challenge_pk": 1})
        )
        self.assertEqual(response.status_code, 403)
