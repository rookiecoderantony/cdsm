from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect  # noqa: F401 (used in some setups)
from django.views.generic import CreateView, DetailView, ListView
from django.db.models import Count, Q
from interactions.forms import CommentForm
from .forms import PostForm
from .models import Post, PostImage


class PostListView(ListView):
    model = Post
    template_name = "posts/post_list.html"
    context_object_name = "posts"
    paginate_by = 12

    def get_queryset(self):
        qs = Post.objects.prefetch_related("images").annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count("comments", distinct=True),
        )

        # Feed mode: "all" (default) or "following"
        feed = self.request.GET.get("feed", "all")
        if feed == "following" and self.request.user.is_authenticated:
            user = self.request.user
            # Posts by users the current user follows + own posts
            following_ids = user.following.values_list("following_id", flat=True)
            qs = qs.filter(
                Q(author__in=following_ids) | Q(author=user)
            )

        # Search query
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(description__icontains=q)
            )

        # Filter by content type
        filter_type = self.request.GET.get("filter", "all")
        if filter_type == "model":
            qs = qs.exclude(model_file="").exclude(model_file__isnull=True)
        elif filter_type == "file":
            qs = qs.exclude(file="").exclude(file__isnull=True)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_query"] = self.request.GET.get("q", "")
        ctx["current_filter"] = self.request.GET.get("filter", "all")
        ctx["current_feed"] = self.request.GET.get("feed", "all")
        return ctx

class PostDetailView(DetailView):
    model = Post
    template_name = "posts/post_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        return Post.objects.prefetch_related(
            "images", "comments__user__profile"
        ).annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count("comments", distinct=True),
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_liked"] = (
            self.request.user.is_authenticated
            and self.object.likes.filter(user=self.request.user).exists()
        )
        ctx["comment_form"] = CommentForm()
        return ctx


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "posts/post_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)

        images = form.cleaned_data.get("images", [])
        for index, image in enumerate(images):
            PostImage.objects.create(post=self.object, image=image, order=index)

        messages.success(self.request, "Post published successfully.")
        return response