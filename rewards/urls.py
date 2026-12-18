from django.urls import path
from . import views

app_name = "rewards"

urlpatterns = [
    path("", views.reward_list, name="list"),
    path("redeem/<int:pk>/", views.redeem_reward, name="redeem"),
]
