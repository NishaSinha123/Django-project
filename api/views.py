from rest_framework import permissions, serializers, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import Organization, User
from challenges.models import Challenge
from collaboration.models import Project, Proposal
from .serializers import ChallengeSerializer, ProjectSerializer, ProposalSerializer


class ReadPublicWriteAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or bool(
            request.user and request.user.is_authenticated
        )


class ChallengeViewSet(viewsets.ModelViewSet):
    serializer_class = ChallengeSerializer
    permission_classes = (ReadPublicWriteAuthenticated,)

    def get_queryset(self):
        queryset = Challenge.objects.select_related("category", "created_by").prefetch_related("upvotes")
        if self.request.user.is_authenticated and (
            self.request.user.is_staff or self.request.user.role == User.Role.MODERATOR
        ):
            return queryset
        return queryset.filter(
            status__in=[Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS, Challenge.Status.SOLVED]
        )

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, status=Challenge.Status.PENDING)

    def perform_update(self, serializer):
        if not (
            self.request.user.is_staff
            or self.request.user.role == User.Role.MODERATOR
            or serializer.instance.created_by_id == self.request.user.pk
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You may only edit your own challenge.")
        serializer.save()

    def perform_destroy(self, instance):
        if not (
            self.request.user.is_staff
            or self.request.user.role == User.Role.MODERATOR
            or instance.created_by_id == self.request.user.pk
        ):
            raise PermissionDenied("You may only delete your own challenge.")
        instance.delete()


class ProposalViewSet(viewsets.ModelViewSet):
    serializer_class = ProposalSerializer
    permission_classes = (ReadPublicWriteAuthenticated,)

    def get_queryset(self):
        return Proposal.objects.select_related("challenge", "proposer")

    def perform_create(self, serializer):
        user = self.request.user
        if user.role not in (User.Role.UNIVERSITY, User.Role.INDUSTRY):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Only university and industry users can submit proposals.")
        if not Organization.objects.filter(user=user).exists():
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Complete your organization profile first.")
        challenge = serializer.validated_data["challenge"]
        if challenge.status not in (Challenge.Status.APPROVED, Challenge.Status.IN_PROGRESS):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Proposals can only be submitted to approved challenges.")
        serializer.save(proposer=user)

    def perform_update(self, serializer):
        if not (
            self.request.user.is_staff
            or self.request.user.role == User.Role.MODERATOR
            or serializer.instance.proposer_id == self.request.user.pk
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You may only edit your own proposal.")
        serializer.save()

    def perform_destroy(self, instance):
        if not (
            self.request.user.is_staff
            or self.request.user.role == User.Role.MODERATOR
            or instance.proposer_id == self.request.user.pk
        ):
            raise PermissionDenied("You may only delete your own proposal.")
        instance.delete()


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = (ReadPublicWriteAuthenticated,)
    queryset = Project.objects.select_related(
        "challenge", "proposal", "lead_organization"
    ).prefetch_related("members", "partners")

    def perform_create(self, serializer):
        proposal = serializer.validated_data.get("proposal")
        if proposal is None:
            raise serializers.ValidationError(
                {"proposal_id": "Provide an accepted proposal to create this project."}
            )
        user = self.request.user
        if not (
            user.is_staff
            or user.role == User.Role.MODERATOR
            or proposal.proposer_id == user.pk
        ):
            raise PermissionDenied(
                "Only the proposal owner or a moderator may create this project."
            )
        if Project.objects.filter(proposal=proposal).exists():
            raise ValidationError(
                {"proposal_id": "A project already exists for this proposal."}
            )
        organization = Organization.objects.filter(user=proposal.proposer).first()
        if organization is None:
            raise ValidationError(
                {"proposal_id": "The proposal owner must have an organization profile."}
            )
        serializer.save(
            challenge=proposal.challenge,
            lead_organization=organization,
            status=Project.Status.PLANNING,
        )

    def perform_update(self, serializer):
        project = serializer.instance
        user = self.request.user
        if not (
            user.is_staff
            or user.role == User.Role.MODERATOR
            or project.lead_organization.user_id == user.pk
        ):
            raise PermissionDenied("Only the project lead may update project dates.")
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        if not (
            user.is_staff
            or user.role == User.Role.MODERATOR
            or instance.lead_organization.user_id == user.pk
        ):
            raise PermissionDenied("Only the project lead may delete the project.")
        instance.delete()
