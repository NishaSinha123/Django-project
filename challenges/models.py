from django.conf import settings
from django.db import models


class Category(models.Model):
    class Name(models.TextChoices):
        HEALTH = "health", "Health"
        EDUCATION = "education", "Education"
        ENVIRONMENT = "environment", "Environment"
        AGRICULTURE = "agriculture", "Agriculture"
        INFRASTRUCTURE = "infrastructure", "Infrastructure"
        GOVERNANCE = "governance", "Governance"
        OTHER = "other", "Other"

    name = models.CharField(max_length=30, choices=Name.choices, unique=True)

    def __str__(self):
        return self.get_name_display()


class Challenge(models.Model):
    class Impact(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        IN_PROGRESS = "in_progress", "In Progress"
        SOLVED = "solved", "Solved"
        REJECTED = "rejected", "Rejected"

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="challenges")
    location = models.CharField(max_length=160)
    impact_level = models.CharField(max_length=12, choices=Impact.choices, default=Impact.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="challenges"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to="challenges/", blank=True)
    upvotes = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="upvoted_challenges", blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("challenges:detail", kwargs={"pk": self.pk})


class Comment(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies"
    )
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author} on {self.challenge}"
