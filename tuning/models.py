from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.urls import reverse


class TuningProfile(models.Model):
    build = models.ForeignKey(
        'builds.Build',
        on_delete=models.CASCADE,
        related_name='tuning_profiles',
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tuning_profiles',
    )

    name = models.CharField(
        max_length=100,
    )

    cpu_boost_mhz = models.PositiveIntegerField(
        default=0,
    )

    gpu_core_mhz = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    gpu_mem_mhz = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    notes = models.TextField(
        max_length=800,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        errors = {}
        if self.cpu_boost_mhz > 6000:
            errors["cpu_boost_mhz"] = "CPU clock cannot exceed 6000 MHz."
        if self.gpu_core_mhz is not None and self.gpu_core_mhz > 4000:
            errors["gpu_core_mhz"] = "GPU core clock/offset value looks out of range."
        if self.gpu_mem_mhz is not None and self.gpu_mem_mhz > 3000:
            errors["gpu_mem_mhz"] = "GPU memory clock/offset value looks out of range."
        if errors:
            raise ValidationError(errors)

    def get_absolute_url(self):
        return reverse("tuning:detail", kwargs={"pk": self.pk})