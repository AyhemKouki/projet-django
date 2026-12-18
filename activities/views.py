from django.shortcuts import render, get_object_or_404
from .models import EnvironmentalActivity

def activity_list(request):
    activities = EnvironmentalActivity.objects.filter(is_active=True)
    return render(request, "activities/activity_list.html", {
        "activities": activities,
    })


def activity_detail(request, pk):
    activity = get_object_or_404(EnvironmentalActivity, pk=pk)
    return render(request, "activities/activity_detail.html", {
        "activity": activity,
    })
