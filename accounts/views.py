from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import ProfileForm, SignUpForm
from django.contrib.auth.models import User


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("posts:list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Welcome to CDSM! Your account is ready.")
        return response


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Welcome back, {self.request.user.username}!")
        return response


def profile_view(request, username):
    from django.db.models import Count
    from posts.models import Post

    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user).prefetch_related("images").annotate(
        likes_count=Count("likes", distinct=True),
        comments_count=Count("comments", distinct=True),
    )

    followers_count = user.followers.count()
    following_count = user.following.count()

    is_following = False
    is_self = False
    if request.user.is_authenticated:
        is_self = request.user == user
        if not is_self:
            is_following = request.user.following.filter(following=user).exists()

    return render(request, "accounts/profile.html", {
        "profile_user": user,
        "posts": posts,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following,
        "is_self": is_self,
    })

class ProfileEditView(LoginRequiredMixin, CreateView):
    """Edit own profile (avatar + bio)."""
    form_class = ProfileForm
    template_name = "accounts/profile_edit.html"
    success_url = reverse_lazy("accounts:profile_edit")

    def get_object(self):
        return self.request.user.profile

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["profile"] = self.request.user.profile
        return ctx

    def get_initial(self):
        initial = super().get_initial()
        profile = self.request.user.profile
        initial["bio"] = profile.bio
        return initial

    def form_valid(self, form):
        # Update the existing profile instead of creating a new one
        profile = self.request.user.profile
        profile.avatar = form.cleaned_data["avatar"] or profile.avatar
        profile.bio = form.cleaned_data["bio"]
        profile.save()
        messages.success(self.request, "Your profile has been updated.")
        return redirect("accounts:profile_edit")