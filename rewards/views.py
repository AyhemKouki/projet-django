from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Reward, PointTransaction
from accounts.models import Profile


def reward_list(request):
    rewards = Reward.objects.filter(is_active=True)
    return render(request, "rewards/reward_list.html", {
        "rewards": rewards,
    })


@login_required
def redeem_reward(request, pk):
    reward = get_object_or_404(Reward, pk=pk, is_active=True)
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        if profile.total_points < reward.points_cost:
            messages.error(request, "You do not have enough EcoPoints to redeem this reward.")
            return redirect("rewards:list")

        if reward.stock == 0:
            messages.error(request, "Sorry, this reward is out of stock.")
            return redirect("rewards:list")

        with transaction.atomic():
            # Deduct points via point transaction
            PointTransaction.objects.create(
                user=user,
                amount=-reward.points_cost,
                transaction_type="reward_redemption",
                description=f"Redeemed reward: {reward.name}",
            )
            # Update stock
            reward.stock -= 1
            reward.save()

        messages.success(request, f"Successfully redeemed {reward.name}! Enjoy your reward.")
        return redirect("rewards:list")

    return render(request, "rewards/redeem_confirm.html", {
        "reward": reward,
        "profile": profile,
    })
