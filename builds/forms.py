from django import forms
from django.core.exceptions import ValidationError

from .models import Build


class BuildForm(forms.ModelForm):
    class Meta:
        model = Build
        fields = [
            "title",
            "description",
            "components",
            "is_public",
        ]

        labels = {
            "title": "Build Title",
            "description": "Build Notes / Description",
            "components": "Components",
            "is_public": "Public Build",
        }

        help_texts = {
            "title": "Enter a clear name for this configuration (at least 3 characters).",
            "description": "Optional notes about use case, cooling, airflow, or tuning (up to 1000 characters).",
            "components": "Select one or more hardware components included in this build.",
            "is_public": "Allow other users to view this build in the public list.",
        }

        error_messages = {
            "title": {
                "required": "Build title is required.",
                "max_length": "Build title must be 100 characters or fewer.",
            },
            "description": {
                "max_length": "Description must be 1000 characters or fewer.",
            },
            "components": {
                "invalid_choice": "One or more selected components are invalid.",
            },
        }

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., 1440p Gaming Rig, Quiet Workstation",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Optional notes about parts, thermals, or intended workload...",
                }
            ),
            "components": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                    "size": 8,
                }
            ),
            "is_public": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if len(title) < 3:
            raise ValidationError("Build title must be at least 3 characters.")
        return title