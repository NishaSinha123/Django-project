from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from accounts.models import Notification, User
from .models import PartnershipRequest, Proposal


@receiver(post_save, sender=Proposal)
def notify_new_proposal(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            user=instance.challenge.created_by,
            message=f"A new solution proposal was submitted for “{instance.challenge.title}”.",
            link=f"/collaboration/proposals/{instance.pk}/",
        )


@receiver(pre_save, sender=Proposal)
def remember_proposal_status(sender, instance, **kwargs):
    instance._previous_status = (
        sender.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
        if instance.pk
        else None
    )


@receiver(post_save, sender=Proposal)
def notify_proposal_accepted(sender, instance, created, **kwargs):
    if (
        not created
        and instance.status == Proposal.Status.ACCEPTED
        and getattr(instance, "_previous_status", None) != Proposal.Status.ACCEPTED
    ):
        Notification.objects.create(
            user=instance.proposer,
            message=f"Your proposal for “{instance.challenge.title}” was accepted.",
            link=f"/collaboration/projects/{instance.project.pk}/",
        )


@receiver(post_save, sender=PartnershipRequest)
def notify_partnership_request(sender, instance, created, **kwargs):
    if created:
        lead = instance.project.lead_organization.user
        if lead != instance.organization.user:
            Notification.objects.create(
                user=lead,
                message=f"{instance.organization.name} requested to partner on your project.",
                link=f"/collaboration/projects/{instance.project.pk}/",
            )
