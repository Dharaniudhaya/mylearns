from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.gamification.services import check_and_unlock_badges

from .models import Language, UserLanguage


def catalog(request):
    """Browse, search, add, switch, and remove any of the 12 supported languages."""
    q = request.GET.get("q", "").strip()
    languages = Language.objects.all()
    if q:
        languages = languages.filter(
            Q(name__icontains=q)
            | Q(native_name__icontains=q)
            | Q(description__icontains=q)
            | Q(region_label__icontains=q)
        )

    enrolled_map = {}
    if request.user.is_authenticated:
        for ul in UserLanguage.objects.filter(user=request.user):
            enrolled_map[ul.language_id] = ul

    enriched = [
        {"language": lang, "enrollment": enrolled_map.get(lang.id)}
        for lang in languages
    ]
    return render(
        request,
        "languages/catalog.html",
        {"items": enriched, "q": q, "enrolled_count": len(enrolled_map)},
    )


@login_required
@require_POST
def add_language(request, code):
    lang = get_object_or_404(Language, code=code)
    UserLanguage.objects.filter(user=request.user, is_active=True).update(is_active=False)
    ul, created = UserLanguage.objects.get_or_create(user=request.user, language=lang)
    ul.is_active = True
    ul.save(update_fields=["is_active", "last_studied_at"])

    profile = request.user.profile
    profile.active_language = lang
    profile.save(update_fields=["active_language", "updated_at"])

    new_badges = check_and_unlock_badges(request.user)
    msg = f"Added {lang.name} to your journey!" if created else f"Switched active language to {lang.name}."
    if new_badges:
        msg += f" Unlocked badge: {new_badges[0]['title']}!"

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "language": lang.name, "code": lang.code, "message": msg, "new_badges": new_badges})

    messages.success(request, msg)
    return redirect("learning:dashboard")


@login_required
@require_POST
def switch_language(request, code):
    lang = get_object_or_404(Language, code=code)
    ul, _ = UserLanguage.objects.get_or_create(user=request.user, language=lang)
    UserLanguage.objects.filter(user=request.user, is_active=True).update(is_active=False)
    ul.is_active = True
    ul.save(update_fields=["is_active", "last_studied_at"])

    profile = request.user.profile
    profile.active_language = lang
    profile.save(update_fields=["active_language", "updated_at"])

    messages.success(request, f"Now learning {lang.flag_emoji} {lang.name}.")
    next_url = request.POST.get("next")
    return redirect(next_url if next_url else "learning:dashboard")


@login_required
@require_POST
def remove_language(request, code):
    lang = get_object_or_404(Language, code=code)
    UserLanguage.objects.filter(user=request.user, language=lang).delete()
    profile = request.user.profile
    if profile.active_language_id == lang.id:
        fallback = UserLanguage.objects.select_related("language").filter(user=request.user).first()
        if fallback:
            fallback.is_active = True
            fallback.save(update_fields=["is_active"])
            profile.active_language = fallback.language
        else:
            profile.active_language = None
        profile.save(update_fields=["active_language", "updated_at"])

    messages.info(request, f"Removed {lang.name} from your active list.")
    return redirect("languages:catalog")
