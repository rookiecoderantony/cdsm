from django.urls import path
from . import views

app_name = "interactions"


urlpatterns = [
    path("posts/<int:post_id>/like/", views.toggle_like, name="toggle_like"),
    path("posts/<int:post_id>/comment/", views.add_comment, name="add_comment"),
    path("u/<str:username>/follow/", views.toggle_follow, name="toggle_follow"),
]