from django.contrib import admin

from .models import PointTransaction, Reward, RewardRedemption


@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "transaction_type", "description", "created_at")
    list_filter = ("transaction_type",)
    search_fields = ("user__username", "description")
    readonly_fields = ("created_at",)


@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = ("name", "points_cost", "stock", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "description")


@admin.register(RewardRedemption)
class RewardRedemptionAdmin(admin.ModelAdmin):
    list_display = ("user", "reward", "points_spent", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username", "reward__name")