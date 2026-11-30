from django.shortcuts import render

# Create your views here.


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from posts.models import Post

from .models import Like


@login_required
@require_POST
def toggle_like(request, post_id):
    """Toggle like on a post. Returns JSON with new state and count."""
    post = get_object_or_404(Post, pk=post_id)

    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        # Already liked → unlike
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        "liked": liked,
        "count": post.likes.count(),
    })