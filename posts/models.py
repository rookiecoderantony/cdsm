from django.conf import settings
from django.db import models
from django.urls import reverse


class Post(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(max_length=1000)
    file = models.FileField(
        upload_to="posts/files/%Y/%m/",
        blank=True,
        null=True,
        help_text="Optional — e.g. .blend, .fbx, .obj, .zip",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Post"
        verbose_name_plural = "Posts"

    def __str__(self) -> str:
        return f"{self.title} — {self.author.username}"

    def get_absolute_url(self) -> str:
        return reverse("posts:detail", kwargs={"pk": self.pk})

    @property
    def has_file(self) -> bool:
        return bool(self.file)

    @property
    def cover_image(self):
        """First image — used as thumbnail in the gallery."""
        return self.images.first()


class PostImage(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="posts/images/%Y/%m/")
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]
        verbose_name = "Post image"
        verbose_name_plural = "Post images"

    def __str__(self) -> str:
        return f"Image #{self.order} for {self.post.title}"