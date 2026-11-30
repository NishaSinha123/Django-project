from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Organization, User
from challenges.models import Category, Challenge
from collaboration.models import Milestone, Project, Proposal


class Command(BaseCommand):
    help = "Create repeatable CivicBridge sample accounts and collaboration data."

    def handle(self, *args, **options):
        users = {}
        demo_users = (
            ("citizen", "citizen", "citizen@example.com"),
            ("university", "university", "university@example.com"),
            ("industry", "industry", "industry@example.com"),
            ("moderator", "moderator", "moderator@example.com"),
        )
        for username, role, email in demo_users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": role,
                    "email": email,
                    "first_name": username.title(),
                    "is_staff": role == User.Role.MODERATOR,
                },
            )
            if created:
                user.set_password("CivicBridge123!")
                user.save(update_fields=["password"])
            users[role] = user

        organization_data = (
            ("university", "Civic Research University", Organization.OrganizationType.UNIVERSITY),
            ("industry", "Northstar Technologies", Organization.OrganizationType.INDUSTRY),
        )
        organizations = {}
        for role, name, organization_type in organization_data:
            organization, _ = Organization.objects.get_or_create(
                user=users[role],
                defaults={
                    "name": name,
                    "organization_type": organization_type,
                    "description": f"Demo {organization_type.label.lower()} partner.",
                    "website": "https://example.org",
                    "verified": True,
                },
            )
            organizations[role] = organization

        categories = {}
        for value, label in Category.Name.choices:
            categories[value], _ = Category.objects.get_or_create(name=value)

        challenge_data = (
            (
                "Cleaner streams for every neighborhood",
                "Residents have reported litter and poor water quality along the local stream. "
                "We need a practical monitoring and cleanup plan that communities can sustain.",
                "environment",
                "Riverside",
                Challenge.Status.APPROVED,
            ),
            (
                "After-school digital learning access",
                "Students in several neighborhoods have limited access to devices and guided "
                "learning after school. Community partners can help close this gap.",
                "education",
                "North District",
                Challenge.Status.PENDING,
            ),
            (
                "Heat-safe public spaces",
                "Identify and improve public spaces so older residents and families can find "
                "shade, drinking water, and reliable heat information.",
                "health",
                "Central Ward",
                Challenge.Status.IN_PROGRESS,
            ),
        )
        challenges = []
        for title, description, category, location, status in challenge_data:
            challenge, _ = Challenge.objects.get_or_create(
                title=title,
                defaults={
                    "description": description,
                    "category": categories[category],
                    "location": location,
                    "impact_level": Challenge.Impact.HIGH,
                    "status": status,
                    "created_by": users[User.Role.CITIZEN],
                },
            )
            challenge.upvotes.add(users[User.Role.UNIVERSITY], users[User.Role.INDUSTRY])
            challenges.append(challenge)

        proposal, _ = Proposal.objects.get_or_create(
            challenge=challenges[0],
            proposer=users[User.Role.UNIVERSITY],
            defaults={
                "summary": "Community stream monitoring and restoration",
                "approach": "Pair university water testing with volunteer cleanup days and "
                "publish a simple monthly watershed report.",
                "timeline": "Six-month pilot",
                "resources_needed": "Water test kits, volunteer training, and local meeting space.",
                "status": Proposal.Status.ACCEPTED,
            },
        )
        project, _ = Project.objects.get_or_create(
            proposal=proposal,
            defaults={
                "challenge": challenges[0],
                "lead_organization": organizations[User.Role.UNIVERSITY],
                "status": Project.Status.ACTIVE,
                "start_date": timezone.localdate(),
                "end_date": timezone.localdate() + timedelta(days=180),
            },
        )
        project.members.add(users[User.Role.UNIVERSITY], users[User.Role.CITIZEN])
        project.partners.add(organizations[User.Role.INDUSTRY])
        proposal.status = Proposal.Status.ACCEPTED
        proposal.save(update_fields=["status"])
        challenges[0].status = Challenge.Status.IN_PROGRESS
        challenges[0].save(update_fields=["status"])
        Milestone.objects.get_or_create(
            project=project,
            title="Complete the first community water survey",
            defaults={"due_date": timezone.localdate() + timedelta(days=30)},
        )
        Milestone.objects.get_or_create(
            project=project,
            title="Publish the baseline report",
            defaults={"due_date": timezone.localdate() + timedelta(days=60)},
        )
        self.stdout.write(self.style.SUCCESS("CivicBridge demo data is ready."))
        self.stdout.write("Demo password for all seeded accounts: CivicBridge123!")
