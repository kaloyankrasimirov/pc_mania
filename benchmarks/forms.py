from django import forms
from django.core.exceptions import ValidationError

from benchmarks.models import BenchmarkResult


class BenchmarkResultForm(forms.ModelForm):
    author_display = forms.CharField(
        label="Benchmark Author",
        required=False,
        disabled=True,
        help_text="Benchmark author is locked after creation.",
    )

    class Meta:
        model = BenchmarkResult
        fields = [
            "build",
            "title",
            "resolution",
            "avg_fps",
            "one_percent_low_fps",
            "score",
            "max_temp_c",
            "tags",
            "notes",
        ]
        labels = {
            "build": "Target Build",
            "title": "Benchmark / Game Title",
            "resolution": "Resolution",
            "avg_fps": "Average FPS",
            "one_percent_low_fps": "1% Low FPS",
            "score": "Benchmark Score",
            "max_temp_c": "Peak Temp (°C)",
            "tags": "Workload Tags",
            "notes": "Run Notes & Settings",
        }
        help_texts = {
            "avg_fps": "Optional if submitting a synthetic/score benchmark.",
            "one_percent_low_fps": "Must not exceed Average FPS.",
            "score": "Optional if submitting FPS metrics.",
            "max_temp_c": "Peak recorded temperature in °C.",
            "notes": "Driver version, presets, upscaling/RT status, or run details.",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g., Cyberpunk 2077 RT Overdrive"}),
            "avg_fps": forms.NumberInput(attrs={"step": "0.1", "placeholder": "e.g., 94.5"}),
            "one_percent_low_fps": forms.NumberInput(attrs={"step": "0.1", "placeholder": "e.g., 68.0"}),
            "score": forms.NumberInput(attrs={"placeholder": "e.g., 14250"}),
            "max_temp_c": forms.NumberInput(attrs={"placeholder": "e.g., 72"}),
            "tags": forms.SelectMultiple(attrs={"size": 4}),
            "notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Graphics preset, driver version, frame pacing notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["author_display"].initial = str(self.instance.author)
            self.fields["build"].disabled = True
        else:
            self.fields.pop("author_display", None)

        for field in self.fields.values():
            css_class = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.SelectMultiple):
                field.widget.attrs["class"] = f"{css_class} form-select".strip()
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = f"{css_class} form-select".strip()
            else:
                field.widget.attrs["class"] = f"{css_class} form-control".strip()

    def clean(self):
        cleaned_data = super().clean()
        avg_fps = cleaned_data.get("avg_fps")
        one_percent_low = cleaned_data.get("one_percent_low_fps")
        score = cleaned_data.get("score")

        if avg_fps is not None and one_percent_low is not None and one_percent_low > avg_fps:
            self.add_error("one_percent_low_fps", "1% low FPS cannot exceed average FPS.")

        if avg_fps is None and score is None:
            raise ValidationError("Provide either average FPS or a benchmark score.")

        return cleaned_data