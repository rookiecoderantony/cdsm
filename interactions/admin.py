from django.contrib import admin
from .models import Comment, Follow, Like

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "post__title")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "body_preview", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "post__title", "body")

    def body_preview(self, obj):
        return obj.body[:60] + ("..." if len(obj.body) > 60 else "")
    body_preview.short_description = "Body"


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("follower", "following", "created_at")
    search_fields = ("follower__username", "following__username")
