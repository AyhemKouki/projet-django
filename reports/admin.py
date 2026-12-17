from django.contrib import admin

from .models import PollutionCategory, PollutionReport


@admin.register(PollutionCategory)
class PollutionCategoryAdmin(admin.ModelAdmin):
    """Admin interface for pollution categories."""

    list_display = ("name", "slug", "icon")
    search_fields = ("name", "slug")


@admin.register(PollutionReport)
class PollutionReportAdmin(admin.ModelAdmin):
    """Admin interface for pollution reports."""

    list_display = ("title", "category", "reporter", "status", "created_at")
    list_filter = ("status", "category", "created_at")
    search_fields = ("title", "description", "address", "reporter__username")
    readonly_fields = ("created_at", "updated_at", "verified_at")
    list_editable = ("status",)