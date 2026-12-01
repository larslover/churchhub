
from django import forms
from .models import VisitorMessage


class VisitorMessageForm(forms.ModelForm):

    class Meta:
        model = VisitorMessage
        fields = ["name", "message"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Your name (optional)",
                "maxlength": "100",
            }),
            "message": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Write your message here...",
                "rows": 4,
                "maxlength": "1000",
            }),
        }

        labels = {
            "name": "Your name",
            "message": "Your message",
        }

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if not message:
            raise forms.ValidationError(
                "Please enter a message."
            )

        return message
