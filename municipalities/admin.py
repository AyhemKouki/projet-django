from django.contrib import admin

from .models import CleaningTask, Municipality


@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "phone", "created_at")
    search_fields = ("name", "region", "address")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")


@admin.register(CleaningTask)
class CleaningTaskAdmin(admin.ModelAdmin):
    list_display = ("title", "municipality", "status", "scheduled_date", "completed_date")
    list_filter = ("status", "municipality")
    search_fields = ("title", "description", "municipality__name")
    autocomplete_fields = ("pollution_report",)
    readonly_fields = ("created_at", "updated_at")