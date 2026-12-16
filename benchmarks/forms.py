from django import forms
from django.core.exceptions import ValidationError

from benchmarks.models import BenchmarkResult, WorkloadTag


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
            "title": forms.TextInput(attrs={"placeholder": "Cyberpunk 2077 RT Overdrive"}),
            "avg_fps": forms.NumberInput(attrs={"step": "0.1", "placeholder": "94.5"}),
            "one_percent_low_fps": forms.NumberInput(attrs={"step": "0.1", "placeholder": "68.0"}),
            "score": forms.NumberInput(attrs={"placeholder": "14250"}),
            "max_temp_c": forms.NumberInput(attrs={"placeholder": "72"}),
            "tags": forms.SelectMultiple(attrs={"size": 4}),
            "notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Graphics preset, driver version, frame pacing notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["author_display"].initial = str(self.instance.author)
            self.fields["build"].disabled = True
        else:
            self.fields.pop("author_display", None)
            if user is not None:
                self.fields["build"].queryset = self.fields["build"].queryset.filter(owner=user)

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


class WorkloadTagForm(forms.ModelForm):
    class Meta:
        model = WorkloadTag
        fields = ["name"]
        labels = {
            "name": "Tag Name",
        }
        help_texts = {
            "name": "Short workload label (2–40 characters).",
        }
        error_messages = {
            "name": {
                "required": "Please enter a workload tag name.",
                "max_length": "Tag name must be 40 characters or fewer.",
                "unique": "A workload tag with this name already exists.",
            },
        }
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ray Tracing, 1440p Ultra, Stress Test",
                }
            ),
        }

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if len(name) < 2:
            raise ValidationError("Tag name must be at least 2 characters.")

        qs = WorkloadTag.objects.filter(name__iexact=name)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("A workload tag with this name already exists.")

        return name


class BenchmarkFilterForm(forms.Form):
    SORT_CHOICES = [
        ("newest", "Newest"),
        ("oldest", "Oldest"),
        ("fps_desc", "Highest Avg FPS"),
        ("fps_asc", "Lowest Avg FPS"),
        ("score_desc", "Highest Score"),
        ("temp_desc", "Highest Temp"),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Game, build, or notes...",
            }
        ),
    )
    resolution = forms.ChoiceField(
        required=False,
        label="Resolution",
        choices=[("", "All Resolutions"), *BenchmarkResult.ResolutionChoices.choices],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    tag = forms.ModelChoiceField(
        required=False,
        queryset=WorkloadTag.objects.order_by("name"),
        empty_label="All Tags",
        label="Workload Tag",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    min_avg_fps = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=6,
        decimal_places=1,
        label="Min Avg FPS",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "step": "0.1",
                "min": 0,
                "placeholder": "60.0",
            }
        ),
    )
    max_temp_c = forms.IntegerField(
        required=False,
        min_value=10,
        max_value=150,
        label="Max Temp (°C)",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": 10,
                "max": 150,
                "placeholder": "80",
            }
        ),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Sort By",
        choices=SORT_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean(self):
        cleaned_data = super().clean() or {}
        cleaned_data["q"] = (cleaned_data.get("q") or "").strip()

        min_avg_fps = cleaned_data.get("min_avg_fps")
        if min_avg_fps is not None and min_avg_fps > 2000:
            self.add_error("min_avg_fps", "Minimum average FPS cannot exceed 2000.")

        return cleaned_data