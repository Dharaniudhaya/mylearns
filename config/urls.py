"""Root URL configuration for MyLearns."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("account/", include("apps.accounts.urls")),
    path("languages/", include("apps.languages.urls")),
    path("learn/", include("apps.learning.urls")),
    path("gamification/", include("apps.gamification.urls")),
]
