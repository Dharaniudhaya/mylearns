import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.gamification.models import UserBadge
from apps.gamification.services import (
    award_learning_xp,
    check_and_unlock_badges,
    ensure_daily_missions,
    get_character_mood,
    update_daily_missions,
)
from apps.languages.models import Language, UserLanguage

from .models import BookmarkedWord, LearningHistory, LearningModule, LessonItem, UserLessonProgress


MODULE_TEMPLATE_MAP = {
    "vocabulary": "learning/modules/vocabulary.html",
    "alphabet": "learning/modules/alphabet.html",
    "grammar": "learning/modules/grammar.html",
    "speaking": "learning/modules/speaking.html",
    "listening": "learning/modules/listening.html",
    "reading": "learning/modules/reading.html",
    "writing": "learning/modules/writing.html",
    "translation": "learning/modules/translation.html",
    "daily-challenges": "learning/modules/daily_challenge.html",
    "quizzes": "learning/modules/quiz.html",
}


def _resolve_active_language(user):
    profile = user.profile
    lang = profile.active_language
    if lang is None:
        ul = UserLanguage.objects.select_related("language").filter(user=user).first()
        if ul:
            lang = ul.language
            profile.active_language = lang
            profile.save(update_fields=["active_language"])
        else:
            lang = Language.objects.first()
            if lang:
                UserLanguage.objects.get_or_create(user=user, language=lang, defaults={"is_active": True})
                profile.active_language = lang
                profile.save(update_fields=["active_language"])
    return lang


@login_required
def dashboard(request):
    """Personalized learning dashboard with streaks, XP, levels, goals, missions, and 3D companion."""
    profile = request.user.profile
    profile.refresh_daily_counter()
    active_lang = _resolve_active_language(request.user)
    enrolled = list(UserLanguage.objects.select_related("language").filter(user=request.user))
    active_enrollment = next((u for u in enrolled if active_lang and u.language_id == active_lang.id), None)

    modules = list(LearningModule.objects.all())
    completed_ids = set(
        UserLessonProgress.objects.filter(
            user=request.user,
            lesson_item__language=active_lang,
            completed=True,
        ).values_list("lesson_item_id", flat=True)
    )
    lang_items = list(LessonItem.objects.filter(language=active_lang))
    module_cards = []
    for mod in modules:
        mod_items = [it for it in lang_items if it.module_slug == mod.slug]
        done = sum(1 for it in mod_items if it.id in completed_ids)
        total = len(mod_items)
        pct = int((done / total) * 100) if total else 0
        module_cards.append({"module": mod, "done": done, "total": total, "percent": pct})

    total_words = UserLessonProgress.objects.filter(
        user=request.user,
        lesson_item__module_slug="vocabulary",
        completed=True,
    ).count()
    missions = ensure_daily_missions(request.user)
    recent_history = LearningHistory.objects.select_related("language").filter(user=request.user)[:6]
    unlocked_badges = UserBadge.objects.select_related("badge").filter(user=request.user)[:4]
    character_mood = get_character_mood(profile)

    return render(
        request,
        "learning/dashboard.html",
        {
            "profile": profile,
            "active_lang": active_lang,
            "active_enrollment": active_enrollment,
            "enrolled": enrolled,
            "module_cards": module_cards,
            "total_words": total_words,
            "missions": missions,
            "recent_history": recent_history,
            "unlocked_badges": unlocked_badges,
            "character_mood": character_mood,
        },
    )


@login_required
def module_hub(request, lang_code):
    """Overview of all 10 learning modules for a chosen language."""
    lang = get_object_or_404(Language, code=lang_code)
    UserLanguage.objects.filter(user=request.user, is_active=True).update(is_active=False)
    ul, _ = UserLanguage.objects.get_or_create(user=request.user, language=lang)
    ul.is_active = True
    ul.save(update_fields=["is_active", "last_studied_at"])
    request.user.profile.active_language = lang
    request.user.profile.save(update_fields=["active_language"])

    modules = LearningModule.objects.all()
    completed_ids = set(
        UserLessonProgress.objects.filter(
            user=request.user,
            lesson_item__language=lang,
            completed=True,
        ).values_list("lesson_item_id", flat=True)
    )
    items = list(LessonItem.objects.filter(language=lang))
    cards = []
    for mod in modules:
        mod_items = [it for it in items if it.module_slug == mod.slug]
        done = sum(1 for it in mod_items if it.id in completed_ids)
        total = len(mod_items)
        cards.append({"module": mod, "done": done, "total": total, "percent": int((done / total) * 100) if total else 0})

    return render(request, "learning/module_hub.html", {"lang": lang, "enrollment": ul, "cards": cards})


@login_required
def module_detail(request, lang_code, module_slug):
    """Dedicated interactive view for any of the 10 learning modules."""
    lang = get_object_or_404(Language, code=lang_code)
    module = get_object_or_404(LearningModule, slug=module_slug)
    all_modules = LearningModule.objects.all()
    items = list(LessonItem.objects.filter(language=lang, module_slug=module_slug))
    completed_ids = set(
        UserLessonProgress.objects.filter(
            user=request.user,
            lesson_item__in=items,
            completed=True,
        ).values_list("lesson_item_id", flat=True)
    )
    bookmarked_terms = set(
        BookmarkedWord.objects.filter(user=request.user, language=lang).values_list("term", flat=True)
    )
    template_name = MODULE_TEMPLATE_MAP.get(module_slug, "learning/modules/vocabulary.html")

    # Quick translation phrasebook helper for Translation module
    phrasebook = []
    if module_slug == "translation":
        phrasebook = list(LessonItem.objects.filter(language=lang, module_slug__in=["vocabulary", "speaking", "translation"]))

    return render(
        request,
        template_name,
        {
            "lang": lang,
            "module": module,
            "all_modules": all_modules,
            "items": items,
            "completed_ids": completed_ids,
            "bookmarked_terms": bookmarked_terms,
            "phrasebook": phrasebook,
            "completed_count": len(completed_ids),
            "total_count": len(items),
        },
    )


@login_required
@require_POST
def complete_lesson_api(request, item_id):
    """JSON endpoint marking a lesson item complete and rewarding XP, streaks, missions, and badges."""
    item = get_object_or_404(LessonItem.objects.select_related("language"), id=item_id)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        payload = {}
    score = int(payload.get("score", 100))

    prog, _ = UserLessonProgress.objects.get_or_create(user=request.user, lesson_item=item)
    first_completion = not prog.completed
    prog.attempts += 1
    prog.best_score = max(prog.best_score, score)
    prog.completed = True
    prog.completed_at = timezone.now()
    prog.save()

    xp = item.xp_reward if first_completion else max(5, item.xp_reward // 4)
    reward = award_learning_xp(
        user=request.user,
        language=item.language,
        module_slug=item.module_slug,
        summary=f"{'Completed' if first_completion else 'Reviewed'} {item.title} in {item.language.name}",
        xp_amount=xp,
        is_quiz=(item.module_slug == "quizzes"),
    )
    reward["first_completion"] = first_completion
    reward["item_id"] = item.id
    return JsonResponse({"ok": True, **reward})


@login_required
@require_POST
def toggle_bookmark_api(request):
    """Toggle bookmark on a vocabulary term or phrase."""
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        data = request.POST

    lang_code = data.get("lang_code", "")
    term = (data.get("term") or "").strip()
    phonetic = (data.get("phonetic") or "").strip()
    translation = (data.get("translation") or "").strip()
    lang = get_object_or_404(Language, code=lang_code)
    if not term:
        return JsonResponse({"ok": False, "error": "Missing term"}, status=400)

    existing = BookmarkedWord.objects.filter(user=request.user, language=lang, term=term).first()
    if existing:
        existing.delete()
        return JsonResponse({"ok": True, "bookmarked": False, "message": f"Removed '{term}' from bookmarks."})

    BookmarkedWord.objects.create(
        user=request.user,
        language=lang,
        term=term,
        phonetic=phonetic,
        translation=translation,
    )
    update_daily_missions(request.user, "bookmarks", 1)
    new_badges = check_and_unlock_badges(request.user)
    return JsonResponse({
        "ok": True,
        "bookmarked": True,
        "message": f"Saved '{term}' to bookmarks!",
        "new_badges": new_badges,
    })


@login_required
def bookmarks_view(request):
    bookmarks = BookmarkedWord.objects.select_related("language").filter(user=request.user)
    return render(request, "learning/bookmarks.html", {"bookmarks": bookmarks})


@login_required
def history_view(request):
    history = LearningHistory.objects.select_related("language").filter(user=request.user)[:60]
    return render(request, "learning/history.html", {"history": history})


@login_required
def translate_lookup_api(request):
    """Instant local phrase lookup across all seeded language items."""
    q = request.GET.get("q", "").strip().lower()
    target_code = request.GET.get("lang", "").strip()
    qs = LessonItem.objects.select_related("language")
    if target_code:
        qs = qs.filter(language__code=target_code)
    matches = []
    if q:
        for item in qs:
            if q in item.target_text.lower() or q in item.translation.lower() or q in item.phonetic.lower():
                matches.append({
                    "language": item.language.name,
                    "flag": item.language.flag_emoji,
                    "speech_code": item.language.speech_code,
                    "term": item.target_text,
                    "phonetic": item.phonetic,
                    "translation": item.translation,
                    "module": item.module_slug,
                })
                if len(matches) >= 8:
                    break
    return JsonResponse({"ok": True, "results": matches})


def tutor_world_view(request):
    """Immersive 3D Learning World combining the rigged Mixamo tutor and preserved Leo talking host."""
    languages = list(Language.objects.all())
    lang_code = request.GET.get("lang", "").strip()
    active_lang = None
    if lang_code:
        active_lang = Language.objects.filter(code=lang_code).first()
    if active_lang is None and request.user.is_authenticated:
        active_lang = _resolve_active_language(request.user)
    if active_lang is None and languages:
        active_lang = languages[0]

    profile = request.user.profile if request.user.is_authenticated else None
    zones = [
        {"id": "conversation", "label": "Conversation Lounge", "desc": "Chat, ask grammar/meaning questions, and get instant replies."},
        {"id": "vocabulary", "label": "Vocabulary Area", "desc": "Explore new words with native audio & flashcards."},
        {"id": "speaking", "label": "Speaking Studio", "desc": "Practice with live microphone speech recognition."},
        {"id": "listening", "label": "Listening Dome", "desc": "Listen to native sentences and verify comprehension."},
        {"id": "grammar", "label": "Grammar Hall", "desc": "Master sentence patterns with interactive explanations."},
        {"id": "quiz", "label": "Quiz Arena", "desc": "Answer challenges to earn XP and celebrate victories!"},
    ]
    return render(
        request,
        "learning/tutor_world.html",
        {
            "languages": languages,
            "active_lang": active_lang,
            "profile": profile,
            "zones": zones,
        },
    )


@require_POST
def tutor_chat_api(request):
    """Ask Your Tutor endpoint returning realistic conversational reply, emotion, and optional exercise."""
    from .tutor_engine import build_tutor_reply

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        data = {}

    lang_code = (data.get("lang_code") or "ja").strip()
    zone = (data.get("zone") or "conversation").strip()
    message = (data.get("message") or "").strip()
    lang = Language.objects.filter(code=lang_code).first() or Language.objects.first()
    if not lang:
        return JsonResponse({"ok": False, "error": "No languages seeded yet."}, status=400)

    result = build_tutor_reply(message, lang, zone)
    return JsonResponse({"ok": True, "language": lang.name, "lang_code": lang.code, **result})


@require_POST
def tutor_check_api(request):
    """Evaluate typed, voice-recognized, or multiple-choice answers and award real XP when authenticated."""
    from .tutor_engine import evaluate_answer

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        data = {}

    item_id = data.get("item_id")
    user_answer = (data.get("user_answer") or "").strip()
    expected = (data.get("expected") or "").strip()
    source = (data.get("source") or "text").strip()
    lang_code = (data.get("lang_code") or "").strip()

    item = None
    if item_id:
        item = LessonItem.objects.select_related("language").filter(id=item_id).first()
        if item and not expected:
            expected = item.correct_answer or item.target_text

    res = evaluate_answer(expected, user_answer, source=source)

    reward = None
    if res["correct"] and request.user.is_authenticated:
        lang = item.language if item else Language.objects.filter(code=lang_code).first()
        if item:
            prog, _ = UserLessonProgress.objects.get_or_create(user=request.user, lesson_item=item)
            first_time = not prog.completed
            prog.attempts += 1
            prog.best_score = max(prog.best_score, res["similarity"])
            prog.completed = True
            prog.completed_at = timezone.now()
            prog.save()
            xp = item.xp_reward if first_time else max(5, item.xp_reward // 4)
            summary = f"Practiced {item.title} with 3D Tutor ({source})"
            is_quiz = item.module_slug == "quizzes"
        else:
            xp = 15
            summary = f"Completed tutor speaking practice ({source})"
            is_quiz = False

        reward = award_learning_xp(
            user=request.user,
            language=lang,
            module_slug=item.module_slug if item else "speaking",
            summary=summary,
            xp_amount=xp,
            is_quiz=is_quiz,
        )

    return JsonResponse({"ok": True, **res, "reward": reward})


def tutor_zone_api(request, lang_code, zone_id):
    """Fetch real SQLite exercises for any of the 6 3D learning world zones."""
    from .tutor_engine import serialize_exercise

    lang = get_object_or_404(Language, code=lang_code)
    zone_map = {
        "conversation": ("speaking", f"{lang.greeting}! Welcome to the Conversation Lounge. Ask me anything about {lang.name} grammar, meanings, or pronunciation!", "wave"),
        "vocabulary": ("vocabulary", f"Welcome to the {lang.name} Vocabulary Area! Tap Listen to hear each word, or speak it aloud to earn XP.", "talk"),
        "speaking": ("speaking", f"Step up to the {lang.name} Speaking Studio! Press the Microphone button and repeat this phrase clearly.", "listen"),
        "listening": ("listening", f"Welcome to the Listening Dome! Play the audio carefully and tell me what you heard.", "listen"),
        "grammar": ("grammar", f"Here in Grammar Hall, let's decode how {lang.name} sentences fit together naturally.", "think"),
        "quiz": ("quizzes", f"Welcome to the Quiz Arena! Ready to test your {lang.name} skills and celebrate a win?", "ask"),
    }
    slug, intro, emotion = zone_map.get(zone_id, zone_map["conversation"])
    items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug=slug))
    if zone_id == "quiz":
        items += list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="daily-challenges"))
    return JsonResponse({
        "ok": True,
        "zone": zone_id,
        "language": lang.name,
        "lang_code": lang.code,
        "speech_code": lang.speech_code,
        "intro": intro,
        "emotion": emotion,
        "exercises": [serialize_exercise(it) for it in items],
    })

