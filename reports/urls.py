from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("", views.ReportListView.as_view(), name="index"),
    path("category/<slug:slug>/", views.category_list, name="category_list"),
    path("submit/", views.submit_report, name="submit_report"),
    path("report/<int:pk>/", views.ReportDetailView.as_view(), name="report_detail"),
    # Admin-only verification – protected by staff check in the view
    path("report/<int:pk>/verify/", views.verify_report, name="verify_report"),
]