from django.contrib import admin
from .models import Badge, DailyMission, UserBadge, UserDailyMission


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "category", "requirement_type", "requirement_value", "xp_bonus")


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ("user", "badge", "unlocked_at")


@admin.register(DailyMission)
class DailyMissionAdmin(admin.ModelAdmin):
    list_display = ("title", "mission_type", "target_count", "xp_reward")


@admin.register(UserDailyMission)
class UserDailyMissionAdmin(admin.ModelAdmin):
    list_display = ("user", "mission", "date", "progress", "completed", "claimed")
