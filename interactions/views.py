from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from posts.models import Post

from .forms import CommentForm
from .models import Comment, Conversation, Follow, Like, Message


# ============================================================
# LIKES
# ============================================================

@login_required
@require_POST
def toggle_like(request, post_id):
    """Toggle like on a post. Returns JSON with new state and count."""
    post = get_object_or_404(Post, pk=post_id)

    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        "liked": liked,
        "count": post.likes.count(),
    })


# ============================================================
# COMMENTS
# ============================================================

@login_required
@require_POST
def add_comment(request, post_id):
    """Add a comment to a post. Returns JSON with rendered comment HTML."""
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST)

    if not form.is_valid():
        return JsonResponse(
            {"ok": False, "errors": form.errors.get_json_data()},
            status=400,
        )

    comment = form.save(commit=False)
    comment.user = request.user
    comment.post = post
    comment.save()

    html = render_to_string(
        "posts/_comment.html",
        {"comment": comment, "user": request.user},
        request=request,
    )

    return JsonResponse({
        "ok": True,
        "html": html,
        "count": post.comments.count(),
    })


# ============================================================
# FOLLOW
# ============================================================

@login_required
@require_POST
def toggle_follow(request, username):
    """Toggle follow a user. Returns JSON with new state and follower count."""
    target = get_object_or_404(User, username=username)

    if target == request.user:
        return JsonResponse(
            {"ok": False, "error": "نمی‌توانی خودت را فالو کنی."},
            status=400,
        )

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target,
    )
    if not created:
        follow.delete()
        is_following = False
    else:
        is_following = True

    return JsonResponse({
        "ok": True,
        "is_following": is_following,
        "followers_count": target.followers.count(),
    })


# ============================================================
# DIRECT MESSAGES
# ============================================================

@login_required
def conversation_list(request):
    """List all conversations for the current user."""
    conversations = Conversation.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).select_related(
        "user1", "user2", "user1__profile", "user2__profile"
    ).prefetch_related("messages")

    items = []
    total_unread = 0
    for conv in conversations:
        other = conv.other_user(request.user)
        last = conv.messages.order_by("-created_at").first()
        unread = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        total_unread += unread
        items.append({
            "conversation": conv,
            "other": other,
            "last": last,
            "unread": unread,
        })

    return render(request, "interactions/conversation_list.html", {
        "items": items,
        "total_unread": total_unread,
    })


@login_required
def conversation_detail(request, conv_id):
    """Show a single conversation and its messages. Marks them as read."""
    conv = get_object_or_404(
        Conversation.objects.select_related(
            "user1", "user2", "user1__profile", "user2__profile"
        ),
        pk=conv_id,
    )
    if request.user not in (conv.user1, conv.user2):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    conv.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    other = conv.other_user(request.user)
    messages_qs = conv.messages.select_related("sender", "sender__profile").order_by("created_at")

    return render(request, "interactions/conversation_detail.html", {
        "conversation": conv,
        "other": other,
        "messages": messages_qs,
    })


@login_required
@require_POST
def send_message(request, conv_id):
    """Send a message in an existing conversation. Returns JSON."""
    conv = get_object_or_404(Conversation, pk=conv_id)
    if request.user not in (conv.user1, conv.user2):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    body = request.POST.get("body", "").strip()
    if not body:
        return JsonResponse({"ok": False, "error": "پیام خالی است."}, status=400)
    if len(body) > 2000:
        return JsonResponse({"ok": False, "error": "پیام بیش از حد طولانی است."}, status=400)

    msg = Message.objects.create(
        conversation=conv,
        sender=request.user,
        body=body,
    )
    conv.save(update_fields=["updated_at"])

    html = render_to_string(
        "interactions/_message_bubble.html",
        {"msg": msg, "user": request.user},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html, "count": conv.messages.count()})


@login_required
@require_POST
def start_conversation(request, username):
    """Start (or get existing) conversation with a user, then redirect to it."""
    other = get_object_or_404(User, username=username)
    if other == request.user:
        return JsonResponse({"ok": False, "error": "نمی‌توانی با خودت مکالمه کنی."}, status=400)

    conv, _ = Conversation.get_or_create_between(request.user, other)
    return redirect("interactions:conversation_detail", conv_id=conv.pk)


@login_required
def unread_count(request):
    """Return JSON with total unread messages count (for header badge)."""
    count = Message.objects.filter(
        Q(conversation__user1=request.user) | Q(conversation__user2=request.user),
        is_read=False,
    ).exclude(sender=request.user).count()
    return JsonResponse({"count": count})


@login_required
def poll_messages(request, conv_id):
    """Return new messages after a given count (for polling)."""
    conv = get_object_or_404(Conversation, pk=conv_id)
    if request.user not in (conv.user1, conv.user2):
        return JsonResponse({"ok": False}, status=403)

    try:
        after = int(request.GET.get("after", "0"))
    except ValueError:
        after = 0

    all_msgs = list(conv.messages.select_related("sender", "sender__profile").order_by("created_at"))
    new_msgs = all_msgs[after:]

    conv.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    rendered = []
    for msg in new_msgs:
        html = render_to_string(
            "interactions/_message_bubble.html",
            {"msg": msg, "user": request.user},
            request=request,
        )
        rendered.append({"id": msg.pk, "html": html})

    return JsonResponse({"ok": True, "new": rendered})



@login_required
def group_list(request):
    """List all public groups (plus groups the user is a member of)."""
    # For MVP: only public groups
    groups = Group.objects.filter(is_public=True).annotate(
        member_count=Count("memberships", distinct=True),
        message_count=Count("messages", distinct=True),
    ).order_by("name")

    # The default public group (name="عمومی") is created on demand
    default_group, _ = Group.objects.get_or_create(
        name="عمومی",
        defaults={"description": "اتاق چت عمومی برای همه‌ی کاربران", "is_public": True},
    )
    # Auto-join current user if not already a member
    GroupMember.objects.get_or_create(group=default_group, user=request.user)

    # Refresh groups after possibly creating default
    groups = Group.objects.filter(is_public=True).annotate(
        member_count=Count("memberships", distinct=True),
        message_count=Count("messages", distinct=True),
    ).order_by("name")

    return render(request, "interactions/group_list.html", {
        "groups": groups,
        "default_group": default_group,
    })


@login_required
def group_detail(request, group_id):
    """Show a single group and its messages. Auto-joins public groups."""
    group = get_object_or_404(Group, pk=group_id)

    if not group.is_public:
        if not GroupMember.objects.filter(group=group, user=request.user).exists():
            return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    # Auto-join public groups
    if group.is_public:
        GroupMember.objects.get_or_create(group=group, user=request.user)

    messages_qs = group.messages.select_related("sender", "sender__profile").order_by("created_at")

    return render(request, "interactions/group_detail.html", {
        "group": group,
        "messages": messages_qs,
    })


@login_required
@require_POST
def send_group_message(request, group_id):
    """Send a message in a group. Returns JSON."""
    group = get_object_or_404(Group, pk=group_id)

    if not group.is_public:
        if not GroupMember.objects.filter(group=group, user=request.user).exists():
            return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    body = request.POST.get("body", "").strip()
    if not body:
        return JsonResponse({"ok": False, "error": "پیام خالی است."}, status=400)
    if len(body) > 2000:
        return JsonResponse({"ok": False, "error": "پیام بیش از حد طولانی است."}, status=400)

    msg = GroupMessage.objects.create(
        group=group,
        sender=request.user,
        body=body,
    )

    html = render_to_string(
        "interactions/_group_message_bubble.html",
        {"msg": msg, "user": request.user},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html, "count": group.messages.count()})


@login_required
def poll_group_messages(request, group_id):
    """Return new group messages after a given count (for polling)."""
    group = get_object_or_404(Group, pk=group_id)

    try:
        after = int(request.GET.get("after", "0"))
    except ValueError:
        after = 0

    all_msgs = list(group.messages.select_related("sender", "sender__profile").order_by("created_at"))
    new_msgs = all_msgs[after:]

    rendered = []
    for msg in new_msgs:
        html = render_to_string(
            "interactions/_group_message_bubble.html",
            {"msg": msg, "user": request.user},
            request=request,
        )
        rendered.append({"id": msg.pk, "html": html})

    return JsonResponse({"ok": True, "new": rendered})