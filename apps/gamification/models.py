from django.contrib.auth.models import User
from django.db import models


class Badge(models.Model):
    """Unlockable gamification badge earned through milestones."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=40, default="award")
    category = models.CharField(max_length=40, default="Milestone")
    requirement_type = models.CharField(
        max_length=40,
        help_text="xp | streak | lessons | languages | bookmarks | quizzes",
    )
    requirement_value = models.PositiveIntegerField(default=1)
    xp_bonus = models.PositiveIntegerField(default=50)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="unlocked_badges")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="earners")
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "badge")
        ordering = ["-unlocked_at"]

    def __str__(self):
        return f"{self.user.username} - {self.badge.title}"


class DailyMission(models.Model):
    """Daily gamified mission template."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    target_count = models.PositiveIntegerField(default=1)
    mission_type = models.CharField(
        max_length=40,
        help_text="lessons | xp | bookmarks | quiz",
    )
    xp_reward = models.PositiveIntegerField(default=40)
    icon = models.CharField(max_length=40, default="target")

    def __str__(self):
        return self.title


class UserDailyMission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="daily_missions")
    mission = models.ForeignKey(DailyMission, on_delete=models.CASCADE)
    date = models.DateField(db_index=True)
    progress = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    claimed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("user", "mission", "date")

    @property
    def percent(self) -> int:
        if self.mission.target_count <= 0:
            return 100
        return min(100, int((self.progress / self.mission.target_count) * 100))

    def __str__(self):
        return f"{self.user.username} - {self.mission.title} ({self.date})"
