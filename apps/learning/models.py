from django.contrib.auth.models import User
from django.db import models


class LearningModule(models.Model):
    """Metadata for the 10 core MyLearns learning modules."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=80)
    subtitle = models.CharField(max_length=140)
    description = models.TextField()
    icon = models.CharField(max_length=40, default="book-open")
    xp_reward = models.PositiveIntegerField(default=25)
    order = models.PositiveIntegerField(default=0)
    accent_tag = models.CharField(max_length=32, default="Core Skill")

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class LessonItem(models.Model):
    """Reusable lesson item backing vocabulary, alphabet, grammar, reading, quizzes, etc."""

    MODULE_SLUGS = [
        ("vocabulary", "Vocabulary"),
        ("alphabet", "Alphabet and Pronunciation"),
        ("grammar", "Grammar"),
        ("speaking", "Speaking"),
        ("listening", "Listening"),
        ("reading", "Reading"),
        ("writing", "Writing"),
        ("translation", "Translation"),
        ("daily-challenges", "Daily Challenges"),
        ("quizzes", "Quizzes"),
    ]

    language = models.ForeignKey("languages.Language", on_delete=models.CASCADE, related_name="lesson_items")
    module_slug = models.SlugField(choices=MODULE_SLUGS, db_index=True)
    title = models.CharField(max_length=120)
    prompt = models.TextField(blank=True)
    target_text = models.TextField()
    phonetic = models.CharField(max_length=160, blank=True)
    translation = models.TextField()
    example_sentence = models.TextField(blank=True)
    example_translation = models.TextField(blank=True)
    explanation = models.TextField(blank=True)
    options_json = models.JSONField(default=list, blank=True)
    correct_answer = models.CharField(max_length=240, blank=True)
    difficulty = models.CharField(max_length=24, default="Beginner")
    xp_reward = models.PositiveIntegerField(default=20)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["language", "module_slug", "order", "id"]

    def __str__(self):
        return f"[{self.language.code}/{self.module_slug}] {self.title}"


class UserLessonProgress(models.Model):
    """Tracks per-user completion of individual LessonItems."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson_item = models.ForeignKey(LessonItem, on_delete=models.CASCADE, related_name="user_progress")
    completed = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField(default=0)
    best_score = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "lesson_item")

    def __str__(self):
        return f"{self.user.username} - {self.lesson_item.title} ({'done' if self.completed else 'in progress'})"


class BookmarkedWord(models.Model):
    """User-saved vocabulary words and phrases for quick review."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookmarked_words")
    language = models.ForeignKey("languages.Language", on_delete=models.CASCADE, related_name="bookmarked_words")
    term = models.CharField(max_length=160)
    phonetic = models.CharField(max_length=160, blank=True)
    translation = models.CharField(max_length=240)
    note = models.CharField(max_length=240, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "language", "term")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.term} ({self.language.name})"


class LearningHistory(models.Model):
    """Chronological feed of completed lessons, quizzes, and XP rewards."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="learning_history")
    language = models.ForeignKey("languages.Language", on_delete=models.SET_NULL, null=True, blank=True)
    module_slug = models.CharField(max_length=60)
    summary = models.CharField(max_length=240)
    xp_earned = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username}: {self.summary} (+{self.xp_earned} XP)"
