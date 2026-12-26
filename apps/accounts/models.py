from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class UserProfile(models.Model):
    """Extended learner profile with gamification state, preferences, and 3D avatar settings."""

    LEVEL_TITLES = [
        (1, "Newcomer"),
        (2, "Explorer"),
        (3, "Word Seeker"),
        (4, "Storyteller"),
        (5, "Polyglot"),
        (6, "Diplomat"),
        (7, "Master Linguist"),
        (8, "World Citizen"),
    ]

    AVATAR_STYLES = [
        ("wine_blazer", "Wine Couture Blazer"),
        ("obsidian_runner", "Obsidian Runner"),
        ("burgundy_scholar", "Burgundy Scholar"),
        ("ivory_envoy", "Ivory Envoy"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(blank=True, default="Exploring new languages and cultures on MyLearns.")
    native_language = models.CharField(max_length=50, default="English")
    active_language = models.ForeignKey(
        "languages.Language",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="active_learners",
    )

    # Gamification metrics
    xp_total = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=1)
    daily_xp_goal = models.PositiveIntegerField(default=100)
    daily_xp_today = models.PositiveIntegerField(default=0)
    daily_goal_minutes = models.PositiveIntegerField(default=15)
    streak_count = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)

    # 3D Companion & Preferences
    avatar_style = models.CharField(max_length=32, choices=AVATAR_STYLES, default="wine_blazer")
    reminder_enabled = models.BooleanField(default=True)
    reminder_time = models.TimeField(default="19:00")
    sound_enabled = models.BooleanField(default=True)
    reduced_motion = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def level_title(self) -> str:
        title = "World Citizen"
        for lvl, label in self.LEVEL_TITLES:
            if self.level >= lvl:
                title = label
        return title

    @property
    def xp_for_current_level(self) -> int:
        return (self.level - 1) * 200

    @property
    def xp_for_next_level(self) -> int:
        return self.level * 200

    @property
    def level_progress_percent(self) -> int:
        span = max(1, self.xp_for_next_level - self.xp_for_current_level)
        earned = max(0, self.xp_total - self.xp_for_current_level)
        return min(100, int((earned / span) * 100))

    @property
    def daily_goal_percent(self) -> int:
        if self.daily_xp_goal <= 0:
            return 100
        return min(100, int((self.daily_xp_today / self.daily_xp_goal) * 100))

    @property
    def display_name(self) -> str:
        full = self.user.get_full_name().strip()
        return full if full else self.user.username

    def refresh_daily_counter(self):
        today = timezone.localdate()
        if self.last_active_date != today:
            self.daily_xp_today = 0

    def record_activity(self, xp_amount: int):
        today = timezone.localdate()
        if self.last_active_date is None:
            self.streak_count = 1
            self.daily_xp_today = 0
        elif self.last_active_date == today:
            pass
        elif (today - self.last_active_date).days == 1:
            self.streak_count += 1
            self.daily_xp_today = 0
        else:
            self.streak_count = 1
            self.daily_xp_today = 0

        self.last_active_date = today
        if self.streak_count > self.longest_streak:
            self.longest_streak = self.streak_count

        self.xp_total += max(0, int(xp_amount))
        self.daily_xp_today += max(0, int(xp_amount))
        self.level = (self.xp_total // 200) + 1
        self.save()

    def __str__(self):
        return f"{self.user.username} (Lv.{self.level} · {self.xp_total} XP)"
