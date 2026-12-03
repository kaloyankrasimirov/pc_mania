from django import forms
from django.core.exceptions import ValidationError
from components.models import Components


class ComponentForm(forms.ModelForm):
    class Meta:
        model = Components
        fields = [
            "category",
            "brand",
            "model",
            "tdp_watts",
            "spec_summary",
        ]

        labels = {
            "category": "Category",
            "brand": "Brand / Manufacturer",
            "model": "Model Name",
            "tdp_watts": "TDP (Watts)",
            "spec_summary": "Specification Summary",
        }

        help_texts = {
            "category": "Select the hardware category for this part.",
            "tdp_watts": "Optional thermal design power in watts (max 1500W).",
            "spec_summary": "Optional concise summary (up to 500 characters).",
        }

        error_messages = {
            "brand": {
                "required": "Brand is required.",
                "max_length": "Brand must be 50 characters or fewer.",
            },
            "model": {
                "required": "Model name is required.",
                "max_length": "Model name must be 50 characters or fewer.",
            },
            "category": {
                "required": "Please choose a component category.",
                "invalid_choice": "Select a valid component category.",
            },
            "tdp_watts": {
                "invalid": "Enter a valid whole number for TDP in watts.",
            },
        }

        widgets = {
            "brand": forms.TextInput(attrs={"placeholder": "e.g., AMD, Sapphire, Corsair"}),
            "model": forms.TextInput(attrs={"placeholder": "e.g., Radeon RX 9070 Nitro+"}),
            "tdp_watts": forms.NumberInput(
                attrs={"placeholder": "e.g., 220", "min": 0, "max": 1500}
            ),
            "spec_summary": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "e.g., 16GB GDDR6, 256-bit, PCIe 5.0",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        lock_identity = kwargs.pop('lock_identity', False)
        super().__init__(*args, **kwargs)

        if lock_identity:
            for field_name in ('category', 'brand', 'model'):
                if field_name in self.fields:
                    self.fields[field_name].disabled=True

    def clean_brand(self):
        brand = (self.cleaned_data.get('brand') or '').strip()
        if not brand:
            raise ValidationError('Brand cannot be empty.')
        return brand

    def clean_model(self):
        model_name = (self.cleaned_data.get('model') or '').strip()
        if not model_name:
            raise ValidationError('Model name cannot be empty.')
        return model_name

    def clean(self):
        cleaned_data = super().clean()
        brand = cleaned_data.get('brand')
        model_name = cleaned_data.get('model_name')
        tdp_watts = cleaned_data.get('tdp_watts')

        if tdp_watts is not None and tdp_watts > 1500:
            self.add_error('tdp_watts', 'TDP cannot exceed 1500W.')

        if brand and model_name:
            qs = Components.objects.filter(
                brand__icontains=brand,
                model__iexact=model_name,
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(f'{brand} {model_name} already exists in the component catalog')

        return cleaned_data