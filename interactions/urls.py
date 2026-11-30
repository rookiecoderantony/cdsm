from django.urls import path

from . import views

app_name = "interactions"

urlpatterns = [
    path("posts/<int:post_id>/like/", views.toggle_like, name="toggle_like"),
]