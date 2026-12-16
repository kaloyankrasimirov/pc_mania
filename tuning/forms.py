from django import forms
from django.core.exceptions import ValidationError

from tuning.models import TuningProfile


class TuningProfileForm(forms.ModelForm):
    author_display = forms.CharField(
        label="Profile Author",
        required=False,
        disabled=True,
        help_text="Profile author is locked after creation.",
    )

    class Meta:
        model = TuningProfile
        fields = [
            "build",
            "name",
            "cpu_boost_mhz",
            "gpu_core_mhz",
            "gpu_mem_mhz",
            "notes",
        ]
        exclude = ["author", "created_at"]
        labels = {
            "build": "Target Build",
            "name": "Profile Name",
            "cpu_boost_mhz": "CPU Boost / Offset (MHz)",
            "gpu_core_mhz": "GPU Core Clock / Offset (MHz)",
            "gpu_mem_mhz": "GPU Memory Clock / Offset (MHz)",
            "notes": "Stability & Voltage Notes",
        }
        help_texts = {
            "cpu_boost_mhz": "Enter target CPU clock or boost offset in MHz (0 if unchanged).",
            "gpu_core_mhz": "Optional GPU core clock or offset in MHz.",
            "gpu_mem_mhz": "Optional GPU memory clock or offset in MHz.",
            "notes": "Optional details on curve/voltage settings, stress tests, or temps.",
        }
        error_messages = {
            "name": {
                "required": "Please give this tuning profile a name.",
                "max_length": "Profile name must be 100 characters or fewer.",
            },
            "cpu_boost_mhz": {
                "min_value": "CPU clock value cannot be negative.",
            },
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g., Daily Undervolt + Curve"}),
            "cpu_boost_mhz": forms.NumberInput(attrs={"placeholder": "0"}),
            "gpu_core_mhz": forms.NumberInput(attrs={"placeholder": "e.g., 3050 or 150"}),
            "gpu_mem_mhz": forms.NumberInput(attrs={"placeholder": "e.g., 2614 or 300"}),
            "notes": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "PBO / curve offsets, power limits, stress test notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if not (self.instance and self.instance.pk) and user is not None:
            self.fields["build"].queryset = self.fields["build"].queryset.filter(owner=user)

        if self.instance and self.instance.pk:
            self.fields["author_display"].initial = str(self.instance.author)
            self.fields["build"].disabled = True
        else:
            self.fields.pop("author_display", None)

        for field in self.fields.values():
            css_class = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = f"{css_class} form-select".strip()
            else:
                field.widget.attrs["class"] = f"{css_class} form-control".strip()

    def clean(self):
        cleaned_data = super().clean()
        cpu = cleaned_data.get("cpu_boost_mhz")
        gpu_core = cleaned_data.get("gpu_core_mhz")
        gpu_mem = cleaned_data.get("gpu_mem_mhz")

        if cpu is not None and gpu_core is None and gpu_mem is None and cpu == 0:
            raise ValidationError(
                "Set a non-zero CPU clock/offset or enter GPU core/memory values."
            )
        return cleaned_data