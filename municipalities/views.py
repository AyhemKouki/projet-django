from django.shortcuts import render, get_object_or_404
from .models import Municipality

def municipality_list(request):
    municipalities = Municipality.objects.all()
    return render(request, "municipalities/municipality_list.html", {
        "municipalities": municipalities,
    })


def municipality_detail(request, slug):
    """Display a specific municipality's detail page with its cleaning tasks."""
    municipality = get_object_or_404(Municipality, slug=slug)
    return render(request, "municipalities/municipality_detail.html", {
        "municipality": municipality,
    })
