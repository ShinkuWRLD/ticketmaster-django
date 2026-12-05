from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    text = forms.CharField(
        label="Your comment",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "What do you think about this event?",
            }
        ),
    )

    class Meta:
        model = Comment
        fields = ["text"]