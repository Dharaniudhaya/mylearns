"""Root URL configuration for MyLearns."""

from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path


def healthz(request):
    """Lightweight liveness check exempted from HTTPS redirect."""
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("account/", include("apps.accounts.urls")),
    path("languages/", include("apps.languages.urls")),
    path("learn/", include("apps.learning.urls")),
    path("gamification/", include("apps.gamification.urls")),
]
