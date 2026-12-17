from django.contrib import admin

from .models import ActivityParticipation, EnvironmentalActivity


@admin.register(EnvironmentalActivity)
class EnvironmentalActivityAdmin(admin.ModelAdmin):
    list_display = ("title", "activity_type", "start_datetime", "points_reward", "is_active")
    list_filter = ("activity_type", "is_active")
    search_fields = ("title", "description", "location")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ActivityParticipation)
class ActivityParticipationAdmin(admin.ModelAdmin):
    list_display = ("user", "activity", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username", "activity__title")