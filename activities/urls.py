from django.urls import path
from . import views

app_name = "activities"

urlpatterns = [
    path("", views.activity_list, name="list"),
    path("activity/<int:pk>/", views.activity_detail, name="detail"),
    path("activity/<int:pk>/participate/", views.participate_activity, name="participate"),
]
