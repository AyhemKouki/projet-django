from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from reports.models import PollutionReport
from rewards.models import PointTransaction
from accounts.models import Profile

@login_required
def dashboard_home(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    reports = PollutionReport.objects.filter(reporter=user).order_by("-created_at")[:10]
    transactions = PointTransaction.objects.filter(user=user).order_by("-created_at")[:10]

    return render(request, "dashboard/dashboard.html", {
        "profile": profile,
        "reports": reports,
        "transactions": transactions,
    })
