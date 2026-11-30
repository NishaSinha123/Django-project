from rest_framework import serializers

from challenges.models import Challenge
from collaboration.models import Project, Proposal


class ChallengeSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)
    upvote_count = serializers.IntegerField(source="upvotes.count", read_only=True)

    class Meta:
        model = Challenge
        fields = (
            "id", "title", "description", "category", "location", "impact_level",
            "status", "created_by", "created_at", "image", "upvote_count",
        )
        read_only_fields = ("status", "created_by", "created_at")


class ProposalSerializer(serializers.ModelSerializer):
    proposer = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Proposal
        fields = (
            "id", "challenge", "proposer", "summary", "approach", "timeline",
            "resources_needed", "status", "created_at",
        )
        read_only_fields = ("proposer", "status", "created_at")


class ProjectSerializer(serializers.ModelSerializer):
    lead_organization = serializers.StringRelatedField(read_only=True)
    members = serializers.StringRelatedField(many=True, read_only=True)
    partners = serializers.StringRelatedField(many=True, read_only=True)
    proposal_id = serializers.PrimaryKeyRelatedField(
        source="proposal",
        queryset=Proposal.objects.filter(status=Proposal.Status.ACCEPTED),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Project
        fields = (
            "id", "challenge", "proposal", "proposal_id", "lead_organization", "members",
            "partners", "status", "start_date", "end_date", "created_at",
        )
        read_only_fields = (
            "challenge", "proposal", "lead_organization", "members", "partners", "status",
            "created_at",
        )

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "End date cannot be before start date."}
            )
        return attrs
