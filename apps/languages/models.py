from django.db import models


class Language(models.Model):
    """Supported learning language with cultural metadata and future career hooks."""

    DIFFICULTY_CHOICES = [
        ("Beginner Friendly", "Beginner Friendly"),
        ("Intermediate", "Intermediate"),
        ("Challenging", "Challenging"),
    ]

    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(max_length=12, unique=True)
    speech_code = models.CharField(max_length=20, default="en-US", help_text="BCP-47 voice code for Web Speech API")
    native_name = models.CharField(max_length=80)
    flag_emoji = models.CharField(max_length=16)
    script_name = models.CharField(max_length=60, default="Latin")
    symbol_char = models.CharField(max_length=12, default="A", help_text="Floating 3D glyph symbol")
    greeting = models.CharField(max_length=80)
    greeting_phonetic = models.CharField(max_length=80, blank=True)
    greeting_meaning = models.CharField(max_length=80, default="Hello")
    difficulty = models.CharField(max_length=30, choices=DIFFICULTY_CHOICES, default="Beginner Friendly")
    description = models.TextField()
    region_label = models.CharField(max_length=80, blank=True)
    career_note = models.CharField(max_length=160, blank=True, help_text="Future expansion: job & career opportunities")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.flag_emoji} {self.name}"


class UserLanguage(models.Model):
    """Tracks each language a user has enrolled in along with individual progress."""

    user = models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="enrolled_languages")
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name="enrollments")
    progress_percent = models.FloatField(default=0.0)
    words_learned = models.PositiveIntegerField(default=0)
    lessons_completed = models.PositiveIntegerField(default=0)
    xp_earned = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=False)
    added_at = models.DateTimeField(auto_now_add=True)
    last_studied_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "language")
        ordering = ["-is_active", "-last_studied_at"]

    def __str__(self):
        return f"{self.user.username} - {self.language.name} ({self.progress_percent:.0f}%)"
