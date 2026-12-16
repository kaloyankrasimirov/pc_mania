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
            "brand": forms.TextInput(attrs={"placeholder": "AMD, Sapphire, Corsair"}),
            "model": forms.TextInput(attrs={"placeholder": "Radeon RX 9070 Nitro+"}),
            "tdp_watts": forms.NumberInput(
                attrs={"placeholder": "220", "min": 0, "max": 1500}
            ),
            "spec_summary": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "16GB GDDR6, 256-bit, PCIe 5.0",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        lock_identity = kwargs.pop('lock_identity', False)
        super().__init__(*args, **kwargs)

        if lock_identity:
            for field_name in ('category', 'brand', 'model'):
                if field_name in self.fields:
                    self.fields[field_name].disabled = True

        for field in self.fields.values():
            css_class = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = f"{css_class} form-select".strip()
            else:
                field.widget.attrs["class"] = f"{css_class} form-control".strip()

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
        cleaned_data = super().clean() or {}
        brand = cleaned_data.get('brand')
        model_name = cleaned_data.get('model')
        tdp_watts = cleaned_data.get('tdp_watts')

        if tdp_watts is not None and tdp_watts > 1500:
            self.add_error('tdp_watts', 'TDP cannot exceed 1500W.')

        if brand and model_name:
            qs = Components.objects.filter(
                brand__iexact=brand,
                model__iexact=model_name,
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(f'{brand} {model_name} already exists in the component catalog')

        return cleaned_data


class ComponentFilterForm(forms.Form):
    SORT_CHOICES = [
        ("brand", "Brand (A–Z)"),
        ("brand_desc", "Brand (Z–A)"),
        ("newest", "Newest"),
        ("tdp_high", "Highest TDP"),
        ("tdp_low", "Lowest TDP"),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "AMD, RX 9070, Corsair",
            }
        ),
    )
    category = forms.ChoiceField(
        required=False,
        label="Category",
        choices=[("", "All Categories"), *Components.CategoryChoices.choices],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    min_tdp = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=1500,
        label="Min TDP (W)",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": 0,
                "max": 1500,
                "placeholder": "0",
            }
        ),
    )
    max_tdp = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=1500,
        label="Max TDP (W)",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": 0,
                "max": 1500,
                "placeholder": "1500",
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

        min_tdp = cleaned_data.get("min_tdp")
        max_tdp = cleaned_data.get("max_tdp")

        if min_tdp is not None and max_tdp is not None and min_tdp > max_tdp:
            self.add_error("max_tdp", "Max TDP must be greater than or equal to Min TDP.")

        return cleaned_data