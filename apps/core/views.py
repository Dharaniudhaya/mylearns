from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render

from apps.gamification.models import Badge
from apps.languages.models import Language
from apps.learning.models import LearningModule, LessonItem


def landing(request):
    """Immersive 3D landing page introducing MyLearns."""
    languages = Language.objects.all()
    modules = LearningModule.objects.all()
    badges = Badge.objects.all()[:6]
    return render(
        request,
        "core/landing.html",
        {
            "languages": languages,
            "modules": modules,
            "badges": badges,
            "total_languages": languages.count(),
            "total_modules": modules.count(),
        },
    )


def features_view(request):
    """Detailed features & future expansion showcase."""
    modules = LearningModule.objects.all()
    roadmap = [
        ("AI Language Tutor", "Context-aware dialogue coach tailored to your native tongue and weak spots.", "Planned"),
        ("AI Conversation Practice", "Realistic roleplay scenarios across cafés, interviews, and travel hubs.", "Planned"),
        ("Real-Time Pronunciation AI", "Phoneme-level pitch and stress scoring powered by neural audio analysis.", "In Design"),
        ("Global Career & Country Hub", "Match language proficiency with international roles and relocation guides.", "Planned"),
        ("Proficiency Tests & Certificates", "Verifiable CEFR/JLPT-aligned digital credentials for your portfolio.", "Planned"),
        ("Community Learning Worlds", "Live voice circles, weekly quests, and peer language exchanges.", "Planned"),
    ]
    return render(request, "core/features.html", {"modules": modules, "roadmap": roadmap})


def about_view(request):
    """Brand philosophy and design ethos."""
    return render(request, "core/about.html")


def global_search(request):
    """Global search across languages, modules, and lesson content."""
    q = request.GET.get("q", "").strip()
    languages = []
    modules = []
    lessons = []
    if q:
        languages = Language.objects.filter(
            Q(name__icontains=q) | Q(native_name__icontains=q) | Q(description__icontains=q)
        )
        modules = LearningModule.objects.filter(
            Q(title__icontains=q) | Q(subtitle__icontains=q) | Q(description__icontains=q)
        )
        lessons = LessonItem.objects.select_related("language").filter(
            Q(title__icontains=q) | Q(target_text__icontains=q) | Q(translation__icontains=q)
        )[:16]
    return render(
        request,
        "core/search.html",
        {"q": q, "languages": languages, "modules": modules, "lessons": lessons},
    )


def future_roadmap_api(request):
    """Clean extension endpoint ready for future AI Tutor, Career Hub, and Proficiency integrations."""
    return JsonResponse({
        "platform": "MyLearns",
        "version": "1.0.0",
        "future_modules": [
            {"key": "ai_tutor", "status": "ready_for_integration"},
            {"key": "ai_conversation", "status": "ready_for_integration"},
            {"key": "pronunciation_scoring", "status": "ready_for_integration"},
            {"key": "career_explorer", "status": "ready_for_integration"},
            {"key": "proficiency_certificates", "status": "ready_for_integration"},
            {"key": "community_circles", "status": "ready_for_integration"},
        ],
    })
