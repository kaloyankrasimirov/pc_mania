from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.urls import reverse


class Components(models.Model):
    class CategoryChoices(models.TextChoices):
        CPU = 'CPU', 'CPU'
        GPU = 'GPU', 'GPU'
        MOTHERBOARD = 'Motherboard', 'Motherboard'
        RAM = 'RAM', 'RAM'
        STORAGE = 'Storage', 'Storage'
        COOLER = 'Cooler', 'Cooler'
        PSU = 'Power supply', 'Power supply'
        CASE = 'Case', 'Case'

    class Meta:
        verbose_name = "Component"
        verbose_name_plural = "Components"


    brand = models.CharField(
        max_length=50,
    )

    model = models.CharField(
        max_length=50,
    )

    category = models.CharField(
        max_length=20,
        choices=CategoryChoices.choices
    )

    tdp_watts = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    spec_summary = models.TextField(
        max_length=500,
        blank=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='added_components',
    )

    def __str__(self):
        return f"{self.brand} {self.model}".strip()

    def clean(self):
        super().clean()
        if self.tdp_watts is not None and self.tdp_watts > 1500:
            raise ValidationError({"tdp_watts": "TDP cannot exceed 1500W."})

    def get_absolute_url(self):
        return reverse("components:detail", kwargs={"pk": self.pk})