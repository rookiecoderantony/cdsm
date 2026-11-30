from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import redirect  # noqa: F401 (used in some setups)
from django.views.generic import CreateView, DetailView, ListView

from interactions.forms import CommentForm

from .forms import PostForm
from .models import Post, PostImage


class PostListView(ListView):
    model = Post
    template_name = "posts/post_list.html"
    context_object_name = "posts"
    paginate_by = 12

    def get_queryset(self):
        return Post.objects.prefetch_related("images").annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count("comments", distinct=True),
        )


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