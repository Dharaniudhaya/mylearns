from django.urls import path
from . import views

app_name = "gamification"

urlpatterns = [
    path("achievements/", views.achievements_view, name="achievements"),
    path("leaderboard/", views.leaderboard_view, name="leaderboard"),
    path("api/claim/<int:mission_rec_id>/", views.claim_mission_api, name="claim_mission_api"),
]
