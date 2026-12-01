from pathlib import Path

from django import forms
from django.core.exceptions import ValidationError

from .models import Post

ALLOWED_FILE_EXTENSIONS = {".blend", ".zip", ".fbx", ".obj"}
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
ALLOWED_MODEL_EXTENSIONS = {".glb", ".gltf"}

MAX_FILE_SIZE_MB = 50
MAX_IMAGE_SIZE_MB = 10
MAX_MODEL_SIZE_MB = 30


class MultipleFileInput(forms.ClearableFileInput):
    """Allow a file input to accept multiple files."""
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """A form field that accepts multiple files."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"multiple": True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return [single_clean(data, initial)]


class PostForm(forms.ModelForm):
    images = MultipleFileField(
        required=True,
        label="Images",
        help_text="Select one or more images for this post.",
    )

    class Meta:
        model = Post
        fields = ("title", "description", "file", "model_file")
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control-glass", "placeholder": "Post title"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control-glass",
                    "rows": 4,
                    "placeholder": "Short description",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["file"].widget.attrs["class"] = "form-control-glass"
        self.fields["model_file"].widget.attrs["class"] = "form-control-glass"
        self.fields["images"].widget.attrs["class"] = "form-control-glass"

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------

    def clean_file(self):
        file = self.cleaned_data.get("file")
        if not file:
            return file

        ext = Path(file.name).suffix.lower()
        if ext not in ALLOWED_FILE_EXTENSIONS:
            raise ValidationError(
                f"File type not supported. Allowed: {', '.join(sorted(ALLOWED_FILE_EXTENSIONS))}"
            )
        if file.size > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise ValidationError(f"File size must not exceed {MAX_FILE_SIZE_MB} MB.")
        return file

    def clean_model_file(self):
        file = self.cleaned_data.get("model_file")
        if not file:
            return file

        ext = Path(file.name).suffix.lower()
        if ext not in ALLOWED_MODEL_EXTENSIONS:
            raise ValidationError(
                "برای پیش‌نمایش سه‌بعدی فقط فایل .glb یا .gltf مجاز است."
            )
        if file.size > MAX_MODEL_SIZE_MB * 1024 * 1024:
            raise ValidationError(
                f"حجم مدل سه‌بعدی نباید بیشتر از {MAX_MODEL_SIZE_MB} مگابایت باشد."
            )
        return file

    def clean_images(self):
        images = self.cleaned_data.get("images") or []
        if not images:
            raise ValidationError("Please upload at least one image.")

        for image in images:
            ext = Path(image.name).suffix.lower()
            if ext not in ALLOWED_IMAGE_EXTENSIONS:
                raise ValidationError(
                    f"Image type not supported: {image.name}. "
                    f"Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}"
                )
            if image.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
                raise ValidationError(
                    f"Image too large: {image.name}. Max {MAX_IMAGE_SIZE_MB} MB."
                )
        return images