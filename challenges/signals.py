from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from accounts.models import Notification
from .models import Challenge


@receiver(pre_save, sender=Challenge)
def remember_challenge_status(sender, instance, **kwargs):
    if instance.pk:
        instance._previous_status = (
            sender.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
        )
    else:
        instance._previous_status = None


@receiver(post_save, sender=Challenge)
def notify_challenge_approval(sender, instance, created, **kwargs):
    if not created and instance.status == Challenge.Status.APPROVED:
        if getattr(instance, "_previous_status", None) != Challenge.Status.APPROVED:
            Notification.objects.create(
                user=instance.created_by,
                message=f"Your challenge “{instance.title}” has been approved.",
                link=f"/challenges/{instance.pk}/",
            )
