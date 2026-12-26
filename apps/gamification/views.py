from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from apps.accounts.models import UserProfile

from .models import Badge, UserBadge, UserDailyMission
from .services import ensure_daily_missions


@login_required
def achievements_view(request):
    badges = Badge.objects.all()
    unlocked_map = {
        ub.badge_id: ub.unlocked_at
        for ub in UserBadge.objects.filter(user=request.user)
    }
    badge_cards = [
        {"badge": b, "unlocked": b.id in unlocked_map, "unlocked_at": unlocked_map.get(b.id)}
        for b in badges
    ]
    missions = ensure_daily_missions(request.user)
    return render(
        request,
        "gamification/achievements.html",
        {
            "badge_cards": badge_cards,
            "unlocked_count": len(unlocked_map),
            "total_badges": len(badge_cards),
            "missions": missions,
            "profile": request.user.profile,
        },
    )


@login_required
@require_POST
def claim_mission_api(request, mission_rec_id):
    rec = get_object_or_404(
        UserDailyMission.objects.select_related("mission"),
        id=mission_rec_id,
        user=request.user,
    )
    if not rec.completed or rec.claimed:
        return JsonResponse({"ok": False, "error": "Mission cannot be claimed right now."}, status=400)
    rec.claimed = True
    rec.save(update_fields=["claimed"])
    profile = request.user.profile
    profile.record_activity(rec.mission.xp_reward)
    return JsonResponse({
        "ok": True,
        "xp_awarded": rec.mission.xp_reward,
        "xp_total": profile.xp_total,
        "level": profile.level,
        "level_title": profile.level_title,
        "message": f"Claimed +{rec.mission.xp_reward} XP from '{rec.mission.title}'!",
    })


def leaderboard_view(request):
    """Global XP & streak leaderboard."""
    leaders = list(
        UserProfile.objects.select_related("user", "active_language")
        .order_by("-xp_total", "-streak_count")[:20]
    )
    return render(request, "gamification/leaderboard.html", {"leaders": leaders})
