from django.contrib import admin, messages

from .models import Category, Challenge, Comment


@admin.action(description="Approve selected challenges")
def approve_challenges(modeladmin, request, queryset):
    pending = queryset.filter(status=Challenge.Status.PENDING)
    updated = 0
    for challenge in pending:
        challenge.status = Challenge.Status.APPROVED
        challenge.save(update_fields=["status"])
        updated += 1
    modeladmin.message_user(request, f"{updated} challenge(s) approved.", messages.SUCCESS)


@admin.action(description="Reject selected challenges")
def reject_challenges(modeladmin, request, queryset):
    for challenge in queryset.filter(status=Challenge.Status.PENDING):
        challenge.status = Challenge.Status.REJECTED
        challenge.save(update_fields=["status"])


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "location", "impact_level", "status", "created_by", "created_at")
    list_filter = ("status", "category", "impact_level")
    search_fields = ("title", "description", "location", "created_by__username")
    actions = (approve_challenges, reject_challenges)


admin.site.register(Category)
admin.site.register(Comment)
