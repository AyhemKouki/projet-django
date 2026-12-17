from django.shortcuts import render

def reward_list(request):
    return render(request, "rewards/reward_list.html")
