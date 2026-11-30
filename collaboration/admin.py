from django.contrib import admin

from .models import Milestone, PartnershipRequest, Project, ProjectUpdate, Proposal


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = ("summary", "challenge", "proposer", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("summary", "challenge__title", "proposer__username")
    readonly_fields = ("status",)


class MilestoneInline(admin.TabularInline):
    model = Milestone
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("challenge", "lead_organization", "status", "start_date", "end_date")
    list_filter = ("status",)
    search_fields = ("challenge__title", "lead_organization__name")
    inlines = (MilestoneInline,)


admin.site.register(Milestone)
admin.site.register(ProjectUpdate)
admin.site.register(PartnershipRequest)
