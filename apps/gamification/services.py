"""Reusable gamification helpers for XP, streaks, badges, and daily missions."""

from django.db.models import Count
from django.utils import timezone

from apps.languages.models import UserLanguage
from apps.learning.models import BookmarkedWord, LearningHistory, UserLessonProgress

from .models import Badge, DailyMission, UserBadge, UserDailyMission


def ensure_daily_missions(user):
    """Guarantee the user has today's daily mission records initialized."""
    today = timezone.localdate()
    missions = DailyMission.objects.all()
    records = []
    for mission in missions:
        rec, _ = UserDailyMission.objects.get_or_create(
            user=user,
            mission=mission,
            date=today,
        )
        records.append(rec)
    return records


def update_daily_missions(user, event_type: str, amount: int = 1):
    """Advance daily missions matching the event_type ('lessons', 'xp', 'bookmarks', 'quiz')."""
    today = timezone.localdate()
    ensure_daily_missions(user)
    active = UserDailyMission.objects.select_related("mission").filter(
        user=user,
        date=today,
        mission__mission_type=event_type,
        completed=False,
    )
    newly_completed = []
    for rec in active:
        rec.progress = min(rec.mission.target_count, rec.progress + amount)
        if rec.progress >= rec.mission.target_count:
            rec.completed = True
            newly_completed.append(rec.mission.title)
        rec.save()
    return newly_completed


def check_and_unlock_badges(user):
    """Evaluate all badge conditions and unlock newly earned badges."""
    profile = user.profile
    unlocked_ids = set(UserBadge.objects.filter(user=user).values_list("badge_id", flat=True))

    stats = {
        "xp": profile.xp_total,
        "streak": profile.streak_count,
        "lessons": UserLessonProgress.objects.filter(user=user, completed=True).count(),
        "languages": UserLanguage.objects.filter(user=user).count(),
        "bookmarks": BookmarkedWord.objects.filter(user=user).count(),
        "quizzes": UserLessonProgress.objects.filter(
            user=user,
            completed=True,
            lesson_item__module_slug="quizzes",
        ).count(),
    }

    newly_unlocked = []
    for badge in Badge.objects.exclude(id__in=unlocked_ids):
        current = stats.get(badge.requirement_type, 0)
        if current >= badge.requirement_value:
            UserBadge.objects.create(user=user, badge=badge)
            if badge.xp_bonus:
                profile.xp_total += badge.xp_bonus
                profile.level = (profile.xp_total // 200) + 1
                profile.save(update_fields=["xp_total", "level", "updated_at"])
            newly_unlocked.append({
                "title": badge.title,
                "description": badge.description,
                "icon": badge.icon,
                "xp_bonus": badge.xp_bonus,
            })
    return newly_unlocked


def award_learning_xp(user, language, module_slug: str, summary: str, xp_amount: int, is_quiz: bool = False):
    """Central transaction helper: records XP, streak, history, language progress, missions, and badges."""
    profile = user.profile
    old_level = profile.level
    profile.record_activity(xp_amount)

    LearningHistory.objects.create(
        user=user,
        language=language,
        module_slug=module_slug,
        summary=summary,
        xp_earned=xp_amount,
    )

    if language is not None:
        ul, _ = UserLanguage.objects.get_or_create(user=user, language=language)
        ul.xp_earned += xp_amount
        completed_count = UserLessonProgress.objects.filter(
            user=user,
            lesson_item__language=language,
            completed=True,
        ).count()
        total_items = max(1, language.lesson_items.count())
        ul.lessons_completed = completed_count
        ul.words_learned = UserLessonProgress.objects.filter(
            user=user,
            lesson_item__language=language,
            lesson_item__module_slug="vocabulary",
            completed=True,
        ).count()
        ul.progress_percent = min(100.0, round((completed_count / total_items) * 100.0, 1))
        ul.save()

    missions_done = []
    missions_done.extend(update_daily_missions(user, "lessons", 1))
    missions_done.extend(update_daily_missions(user, "xp", xp_amount))
    if is_quiz:
        missions_done.extend(update_daily_missions(user, "quiz", 1))

    new_badges = check_and_unlock_badges(user)
    leveled_up = profile.level > old_level

    return {
        "xp_awarded": xp_amount,
        "xp_total": profile.xp_total,
        "level": profile.level,
        "level_title": profile.level_title,
        "level_progress": profile.level_progress_percent,
        "streak": profile.streak_count,
        "daily_xp_today": profile.daily_xp_today,
        "daily_goal_percent": profile.daily_goal_percent,
        "leveled_up": leveled_up,
        "new_badges": new_badges,
        "missions_done": missions_done,
        "character_reaction": "celebrate" if (leveled_up or new_badges) else "wave",
    }


def get_character_mood(profile) -> str:
    """Determine reactive 3D companion animation state from learner momentum."""
    if profile.daily_goal_percent >= 100:
        return "celebrate"
    if profile.streak_count >= 5:
        return "run"
    if profile.daily_xp_today > 0:
        return "walk"
    return "idle"
