from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.landing, name="landing"),
    path("features/", views.features_view, name="features"),
    path("about/", views.about_view, name="about"),
    path("search/", views.global_search, name="search"),
    path("api/roadmap/", views.future_roadmap_api, name="roadmap_api"),
]
