from django.urls import path
from . import views

app_name = "learning"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("world/", views.tutor_world_view, name="tutor_world"),
    path("bookmarks/", views.bookmarks_view, name="bookmarks"),
    path("history/", views.history_view, name="history"),
    path("api/complete/<int:item_id>/", views.complete_lesson_api, name="complete_lesson_api"),
    path("api/bookmark/", views.toggle_bookmark_api, name="toggle_bookmark_api"),
    path("api/translate/", views.translate_lookup_api, name="translate_lookup_api"),
    path("api/tutor/chat/", views.tutor_chat_api, name="tutor_chat_api"),
    path("api/tutor/check/", views.tutor_check_api, name="tutor_check_api"),
    path("api/tutor/zone/<str:lang_code>/<str:zone_id>/", views.tutor_zone_api, name="tutor_zone_api"),
    path("<str:lang_code>/", views.module_hub, name="module_hub"),
    path("<str:lang_code>/<slug:module_slug>/", views.module_detail, name="module_detail"),
]
