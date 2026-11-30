from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CITIZEN = "citizen", "Citizen"
        UNIVERSITY = "university", "University"
        INDUSTRY = "industry", "Industry"
        MODERATOR = "moderator", "Admin / Moderator"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CITIZEN)

    @property
    def is_moderator(self):
        return self.is_staff or self.role == self.Role.MODERATOR


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"Profile: {self.user.username}"


class Organization(models.Model):
    class OrganizationType(models.TextChoices):
        UNIVERSITY = "university", "University"
        INDUSTRY = "industry", "Industry"
        NGO = "ngo", "NGO"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization"
    )
    name = models.CharField(max_length=180)
    organization_type = models.CharField(max_length=20, choices=OrganizationType.choices)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="organizations/", blank=True)
    verified = models.BooleanField(default=False)
    requested_verification_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.CharField(max_length=240)
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user}: {self.message}"
