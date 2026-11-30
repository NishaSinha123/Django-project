from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Notification, Organization, Profile, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (("CivicBridge", {"fields": ("role",)}),)
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("CivicBridge", {"fields": ("role",)}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")


@admin.action(description="Verify selected organizations")
def verify_organizations(modeladmin, request, queryset):
    queryset.update(verified=True)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "organization_type", "user", "verified")
    list_filter = ("organization_type", "verified")
    search_fields = ("name", "user__username", "user__email")
    actions = (verify_organizations,)


admin.site.register(Profile)
admin.site.register(Notification)
