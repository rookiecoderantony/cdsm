from pathlib import Path

from django import forms
from django.core.exceptions import ValidationError

from .models import Post

ALLOWED_EXTENSIONS = {".blend", ".zip", ".fbx", ".obj"}
MAX_FILE_SIZE_MB = 50


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("title", "description", "image", "file")
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "عنوان پست"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 4, "placeholder": "توضیح کوتاه"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["image"].widget.attrs["class"] = "form-control"
        self.fields["file"].widget.attrs["class"] = "form-control"

    def clean_file(self):
        file = self.cleaned_data.get("file")
        if not file:
            return file

        ext = Path(file.name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                f"فرمت فایل پشتیبانی نمی‌شود. مجاز: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            )

        if file.size > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise ValidationError(
                f"حجم فایل نباید بیشتر از {MAX_FILE_SIZE_MB} مگابایت باشد."
            )

        return file