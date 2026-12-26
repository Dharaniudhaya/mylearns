from django.urls import path
from . import views

app_name = "languages"

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("add/<str:code>/", views.add_language, name="add"),
    path("switch/<str:code>/", views.switch_language, name="switch"),
    path("remove/<str:code>/", views.remove_language, name="remove"),
]
