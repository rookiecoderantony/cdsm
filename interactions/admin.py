from django.contrib import admin

from .models import Comment, Conversation, Follow, Like, Message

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



@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "user1", "user2", "updated_at")
    search_fields = ("user1__username", "user2__username")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("sender", "conversation", "body_preview", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    search_fields = ("sender__username", "body")

    def body_preview(self, obj):
        return obj.body[:60] + ("..." if len(obj.body) > 60 else "")
    body_preview.short_description = "Body"



from .models import Comment, Conversation, Follow, Group, GroupMember, GroupMessage, Like, Message


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "is_public", "created_by", "created_at")
    search_fields = ("name", "description")


@admin.register(GroupMember)
class GroupMemberAdmin(admin.ModelAdmin):
    list_display = ("group", "user", "joined_at")
    list_filter = ("group",)
    search_fields = ("user__username", "group__name")


@admin.register(GroupMessage)
class GroupMessageAdmin(admin.ModelAdmin):
    list_display = ("group", "sender", "body_preview", "created_at")
    list_filter = ("group", "created_at")
    search_fields = ("sender__username", "body")

    def body_preview(self, obj):
        return obj.body[:60] + ("..." if len(obj.body) > 60 else "")
    body_preview.short_description = "Body"