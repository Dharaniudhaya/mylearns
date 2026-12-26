"""Global template context processor for navbar stats and active language."""

from apps.languages.models import UserLanguage


def global_nav_context(request):
    context = {
        "nav_profile": None,
        "nav_active_language": None,
        "nav_enrolled_languages": [],
    }
    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        if profile:
            profile.refresh_daily_counter()
            context["nav_profile"] = profile
            context["nav_active_language"] = profile.active_language
        enrolled = list(
            UserLanguage.objects.select_related("language").filter(user=request.user)
        )
        context["nav_enrolled_languages"] = enrolled
        if not context["nav_active_language"] and enrolled:
            context["nav_active_language"] = enrolled[0].language
    return context
