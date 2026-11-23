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
    image = models.ImageField(upload_to="posts/images/%Y/%m/")
    file = models.FileField(
        upload_to="posts/files/%Y/%m/",
        blank=True,
        null=True,
        help_text="اختیاری — مثلاً .blend، .fbx، .obj، .zip",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "پست"
        verbose_name_plural = "پست‌ها"

    def __str__(self) -> str:
        return f"{self.title} — {self.author.username}"

    def get_absolute_url(self) -> str:
        return reverse("posts:detail", kwargs={"pk": self.pk})

    @property
    def has_file(self) -> bool:
        return bool(self.file)