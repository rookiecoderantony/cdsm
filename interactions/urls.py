from django.urls import path

from . import views

app_name = "interactions"

urlpatterns = [
    path("posts/<int:post_id>/like/", views.toggle_like, name="toggle_like"),
    path("posts/<int:post_id>/comment/", views.add_comment, name="add_comment"),
    path("u/<str:username>/follow/", views.toggle_follow, name="toggle_follow"),
    path("u/<str:username>/message/", views.start_conversation, name="start_conversation"),
    path("messages/", views.conversation_list, name="conversation_list"),
    path("messages/<int:conv_id>/", views.conversation_detail, name="conversation_detail"),
    path("messages/<int:conv_id>/send/", views.send_message, name="send_message"),
    path("messages/<int:conv_id>/poll/", views.poll_messages, name="poll_messages"),
    path("messages/unread-count/", views.unread_count, name="unread_count"),
]