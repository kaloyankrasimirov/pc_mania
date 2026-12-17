from django import forms

from components.models import Components
from .models import Build


class BuildForm(forms.ModelForm):
    class Meta:
        model = Build
        fields = ["title", "description", "photo", "is_public"]
        labels = {
            "title": "Build Title",
            "description": "Build Notes / Description",
            "photo": "Build Photo",
            "is_public": "Public Build",
        }
        help_texts = {
            "title": "Enter a clear name for this configuration (at least 3 characters).",
            "description": "Optional notes about use case, cooling, airflow, or tuning (up to 1000 characters).",
            "photo": "Optional photo of your rig (JPG, PNG, or WebP).",
            "is_public": "Allow other users to view this build in the public list.",
        }
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "My build",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Optional notes about parts, thermals, or intended workload...",
            }),
            "photo": forms.ClearableFileInput(attrs={
                "class": "form-control", "accept": "image/*"
            })
            ,
            "is_public": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    CATEGORY_FIELDS = [
        ("cpu", "CPU", Components.CategoryChoices.CPU),
        ("gpu", "GPU", Components.CategoryChoices.GPU),
        ("motherboard", "Motherboard", Components.CategoryChoices.MOTHERBOARD),
        ("ram", "RAM", Components.CategoryChoices.RAM),
        ("storage", "Storage", Components.CategoryChoices.STORAGE),
        ("cooler", "Cooler", Components.CategoryChoices.COOLER),
        ("psu", "Power Supply", Components.CategoryChoices.PSU),
        ("case", "Case", Components.CategoryChoices.CASE),
    ]

    field_order = [
        "title",
        "description",
        "cpu",
        "gpu",
        "motherboard",
        "ram",
        "storage",
        "cooler",
        "psu",
        "case",
        "photo",
        "is_public",
    ]

    cpu = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.CPU).order_by("brand", "model"),
        required=False,
        empty_label="-Select CPU-",
        label="CPU",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    gpu = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.GPU).order_by("brand", "model"),
        required=False,
        empty_label="-Select GPU-",
        label="GPU",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    motherboard = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.MOTHERBOARD).order_by("brand", "model"),
        required=False,
        empty_label="-Select Motherboard-",
        label="Motherboard",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    ram = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.RAM).order_by("brand", "model"),
        required=False,
        empty_label="-Select RAM-",
        label="RAM",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    storage = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.STORAGE).order_by("brand", "model"),
        required=False,
        empty_label="-Select Storage-",
        label="Storage",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    cooler = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.COOLER).order_by("brand", "model"),
        required=False,
        empty_label="-Select Cooler-",
        label="Cooler",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    psu = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.PSU).order_by("brand", "model"),
        required=False,
        empty_label="-Select Power Supply-",
        label="Power Supply",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    case = forms.ModelChoiceField(
        queryset=Components.objects.filter(category=Components.CategoryChoices.CASE).order_by("brand", "model"),
        required=False,
        empty_label="-Select Case-",
        label="Case",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            category_to_field = {cat: field_name for field_name, _, cat in self.CATEGORY_FIELDS}
            for component in self.instance.components.all():
                field_name = category_to_field.get(component.category)
                if field_name and field_name in self.fields:
                    self.fields[field_name].initial = component

    def clean(self):
        cleaned_data = super().clean()
        selected_components = [
            cleaned_data[field_name]
            for field_name, _, _ in self.CATEGORY_FIELDS
            if cleaned_data.get(field_name)
        ]

        if not selected_components:
            raise forms.ValidationError("Please select at least one component for this build.")

        cleaned_data["selected_components"] = selected_components
        return cleaned_data

    def save(self, commit=True):
        build = super().save(commit=commit)
        selected_components = self.cleaned_data.get("selected_components", [])

        if commit:
            build.components.set(selected_components)
        else:
            old_save_m2m = self.save_m2m

            def save_m2m():
                old_save_m2m()
                build.components.set(selected_components)

            self.save_m2m = save_m2m
        return build