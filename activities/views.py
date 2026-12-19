from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import EnvironmentalActivity, ActivityParticipation
from rewards.models import PointTransaction


def activity_list(request):
    activities = EnvironmentalActivity.objects.filter(is_active=True)
    return render(request, "activities/activity_list.html", {
        "activities": activities,
    })


def activity_detail(request, pk):
    activity = get_object_or_404(EnvironmentalActivity, pk=pk)
    user_participation = None
    if request.user.is_authenticated:
        user_participation = ActivityParticipation.objects.filter(
            user=request.user, activity=activity
        ).first()
    return render(request, "activities/activity_detail.html", {
        "activity": activity,
        "user_participation": user_participation,
    })


@login_required
def participate_activity(request, pk):
    """Register the logged-in user for an activity and award EcoPoints."""
    activity = get_object_or_404(EnvironmentalActivity, pk=pk, is_active=True)

    if not activity.is_future:
        messages.error(request, "You can only participate in upcoming activities.")
        return redirect("activities:detail", pk=activity.pk)

    if activity.is_full:
        messages.error(request, "Sorry, this activity is at full capacity.")
        return redirect("activities:detail", pk=activity.pk)

    existing = ActivityParticipation.objects.filter(
        user=request.user, activity=activity
    ).first()
    if existing:
        if existing.status == "cancelled":
            messages.error(request, "You previously cancelled your participation in this activity.")
        else:
            messages.info(request, "You are already registered for this activity.")
        return redirect("activities:detail", pk=activity.pk)

    with transaction.atomic():
        participation = ActivityParticipation.objects.create(
            user=request.user,
            activity=activity,
            status="registered",
        )
        # Award points for participating (one award per user per activity).
        PointTransaction.objects.create(
            user=request.user,
            amount=activity.points_reward,
            transaction_type="activity_participation",
            activity=activity,
            description=f"Participated in activity: {activity.title}",
        )

    messages.success(
        request,
        f"You're registered for {activity.title}! +{activity.points_reward} EcoPoints awarded.",
    )
    return redirect("activities:detail", pk=activity.pk)
