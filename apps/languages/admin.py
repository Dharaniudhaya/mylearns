from django.contrib import admin
from .models import Language, UserLanguage


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ("flag_emoji", "name", "code", "native_name", "difficulty", "order")
    search_fields = ("name", "code", "native_name")


@admin.register(UserLanguage)
class UserLanguageAdmin(admin.ModelAdmin):
    list_display = ("user", "language", "progress_percent", "xp_earned", "is_active")
    list_filter = ("language", "is_active")
