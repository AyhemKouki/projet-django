from django.shortcuts import render

def municipality_list(request):
    return render(request, "municipalities/municipality_list.html")
