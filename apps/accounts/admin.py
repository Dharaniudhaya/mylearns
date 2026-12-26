from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "level", "xp_total", "streak_count", "active_language", "avatar_style")
    search_fields = ("user__username", "user__email")
