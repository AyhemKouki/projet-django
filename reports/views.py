from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.generic import ListView, DetailView
from django.http import Http404

from .models import PollutionCategory, PollutionReport
from .forms import PollutionReportForm
from rewards.models import PointTransaction
from municipalities.models import CleaningTask


def category_list(request, slug=None):
    """List reports in a given category; also usable as a category index."""
    category = None
    if slug:
        category = get_object_or_404(PollutionCategory, slug=slug)
    reports = (
        PollutionReport.objects.filter(category=category)
        if category
        else PollutionReport.objects.none()
    )
    return render(request, "reports/category_list.html", {
        "category": category,
        "reports": reports,
        "categories": PollutionCategory.objects.all(),
    })


@login_required
def submit_report(request):
    """Citizen submits a new pollution report."""
    if request.method == "POST":
        form = PollutionReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.status = "pending"
            report.save()
            messages.success(
                request, "Your report has been submitted and is pending verification."
            )
            return redirect("reports:report_detail", pk=report.pk)
    else:
        form = PollutionReportForm()
    return render(request, "reports/submit_report.html", {"form": form})


class ReportListView(ListView):
    """List of reports filtered by status or category."""
    model = PollutionReport
    template_name = "reports/report_list.html"
    context_object_name = "reports"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset()
        status = self.request.GET.get("status")
        category = self.request.GET.get("category")
        if status:
            qs = qs.filter(status=status)
        if category:
            qs = qs.filter(category_id=category)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["statuses"] = list(PollutionReport.STATUS_CHOICES)
        ctx["categories"] = PollutionCategory.objects.all()
        return ctx


class ReportDetailView(DetailView):
    model = PollutionReport
    template_name = "reports/report_detail.html"
    context_object_name = "report"


@login_required
def verify_report(request, pk):
    """Admin-only view to verify or reject a report."""
    report = get_object_or_404(PollutionReport, pk=pk)
    if not request.user.is_staff:
        raise Http404("You do not have permission to access this page.")

    if request.method == "POST":
        action = request.POST.get("action") or request.GET.get("action", "verify")
        if action == "verify":
            if report.status == "verified":
                messages.warning(
                    request,
                    "This report is already verified, so no points were awarded again.",
                )
                return redirect("reports:report_detail", pk=report.pk)
            report.status = "verified"
            report.verified_at = timezone.now()
            report.save()

            # Award points
            PointTransaction.objects.create(
                user=report.reporter,
                amount=20,
                transaction_type="report_verified",
                description=f"Points for verified report: {report.title}",
                report=report,
            )

            # Auto-create a cleaning task for the associated municipality
            municipality = report.municipality
            if municipality:
                CleaningTask.objects.get_or_create(
                    municipality=municipality,
                    title=f"Cleanup: {report.title}",
                    defaults={
                        "description": f"Cleanup task arising from report: {report.description[:200]}",
                        "status": "assigned",
                        "team_leader": "",
                        "team_size": 0,
                    }
                )

            messages.success(
                request,
                f"Report verified. +20 EcoPoints were awarded to {report.reporter.username}.",
            )
        elif action == "reject":
            report.status = "rejected"
            report.save()
            messages.warning(request, "Report rejected.")
        return redirect("reports:report_detail", pk=report.pk)
    return render(request, "reports/verify_report.html", {
            "report": report,
            "action": request.GET.get("action", "verify"),
        })