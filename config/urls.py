from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),
    path("municipalities/", include("municipalities.urls", namespace="municipalities")),
    path("rewards/", include("rewards.urls", namespace="rewards")),
    path("activities/", include("activities.urls", namespace="activities")),
    path("reports/", include("reports.urls", namespace="reports")),
    path("", include("core.urls")),
]
