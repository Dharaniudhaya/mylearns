from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from apps.gamification.models import UserBadge
from apps.languages.models import UserLanguage
from apps.learning.models import BookmarkedWord, LearningHistory, UserLessonProgress

from .forms import ProfileSettingsForm, SignUpForm


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("learning:dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = User.objects.create_user(
            username=form.cleaned_data["username"],
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password"],
            first_name=form.cleaned_data["first_name"],
        )
        profile = user.profile
        profile.native_language = form.cleaned_data["native_language"]
        profile.save()
        login(request, user)
        messages.success(request, f"Welcome to MyLearns, {profile.display_name}! Choose your first language.")
        return redirect("languages:catalog")
    return render(request, "accounts/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("learning:dashboard")
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is None and "@" in username:
            found = User.objects.filter(email__iexact=username).first()
            if found:
                user = authenticate(request, username=found.username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.profile.display_name}!")
            next_url = request.GET.get("next") or request.POST.get("next")
            return redirect(next_url if next_url else "learning:dashboard")
        error = "Invalid username/email or password."
    return render(request, "accounts/login.html", {"error": error})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out. See you tomorrow!")
    return redirect("core:landing")


@login_required
def profile_view(request):
    profile = request.user.profile
    enrolled = UserLanguage.objects.select_related("language").filter(user=request.user)
    badges = UserBadge.objects.select_related("badge").filter(user=request.user)
    recent_history = LearningHistory.objects.select_related("language").filter(user=request.user)[:8]
    stats = {
        "lessons": UserLessonProgress.objects.filter(user=request.user, completed=True).count(),
        "bookmarks": BookmarkedWord.objects.filter(user=request.user).count(),
        "languages": enrolled.count(),
        "badges": badges.count(),
    }
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "enrolled": enrolled,
            "badges": badges,
            "recent_history": recent_history,
            "stats": stats,
        },
    )


@login_required
def settings_view(request):
    profile = request.user.profile
    form = ProfileSettingsForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        first_name = request.POST.get("first_name", "").strip()
        if first_name:
            request.user.first_name = first_name
            request.user.save(update_fields=["first_name"])
        messages.success(request, "Your preferences and 3D companion settings have been saved.")
        return redirect("accounts:settings")
    return render(request, "accounts/settings.html", {"form": form, "profile": profile})
