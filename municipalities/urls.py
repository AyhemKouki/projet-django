from django.urls import path
from . import views

app_name = "municipalities"

urlpatterns = [
    path("", views.municipality_list, name="list"),
    path("municipality/<slug:slug>/", views.municipality_detail, name="detail"),
]
