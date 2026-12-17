from django.shortcuts import render

def activity_list(request):
    return render(request, "activities/activity_list.html")
