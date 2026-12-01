from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from .models import Comment, Follow, Like
from posts.models import Post

from .forms import CommentForm
from .models import Comment, Like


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



@login_required
@require_POST
def toggle_follow(request, username):
    """Toggle follow a user. Returns JSON with new state and follower count."""
    from django.contrib.auth.models import User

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