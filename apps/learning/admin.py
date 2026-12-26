from django.contrib import admin
from .models import BookmarkedWord, LearningHistory, LearningModule, LessonItem, UserLessonProgress


@admin.register(LearningModule)
class LearningModuleAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "slug", "xp_reward", "accent_tag")


@admin.register(LessonItem)
class LessonItemAdmin(admin.ModelAdmin):
    list_display = ("language", "module_slug", "title", "xp_reward", "order")
    list_filter = ("language", "module_slug")
    search_fields = ("title", "target_text", "translation")


@admin.register(UserLessonProgress)
class UserLessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson_item", "completed", "attempts", "best_score")


@admin.register(BookmarkedWord)
class BookmarkedWordAdmin(admin.ModelAdmin):
    list_display = ("user", "language", "term", "translation", "created_at")


@admin.register(LearningHistory)
class LearningHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "language", "module_slug", "summary", "xp_earned", "created_at")
