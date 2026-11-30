from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={
                "class": "form-control-glass",
                "rows": 3,
                "placeholder": "نظر خود را بنویسید...",
            }),
        }

    def clean_body(self):
        body = self.cleaned_data.get("body", "").strip()
        if len(body) < 2:
            raise forms.ValidationError("نظر باید حداقل ۲ کاراکتر باشد.")
        return body