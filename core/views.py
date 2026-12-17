from django.shortcuts import render


def landing(request):
    """Public landing page."""
    return render(request, "core/landing.html")