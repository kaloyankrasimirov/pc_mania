from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.urls import reverse


class WorkloadTag(models.Model):
    name = models.CharField(
        max_length=40,
        unique=True,
    )

    def clean(self):
        super().clean()
        if self.name:
            self.name = self.name.strip()
            qs = WorkloadTag.objects.filter(name__iexact=self.name)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"name": "A workload tag with this name already exists."})

    def __str__(self):
        return self.name



class BenchmarkResult(models.Model):
    class ResolutionChoices(models.TextChoices):
        FHD_1080P = '1080p', '1080p'
        QHD_1440P = '1440p', '1440p'
        UHD_4K = '4K', '4K'

    build = models.ForeignKey(
        'builds.Build',
        on_delete=models.CASCADE,
        related_name='benchmarks',
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='benchmarks',
    )

    title = models.CharField(
        max_length=120,
    )

    resolution = models.CharField(
        max_length=20,
        choices=ResolutionChoices.choices,
        default=ResolutionChoices.QHD_1440P,
    )

    avg_fps = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        null=True,
        blank=True,
    )

    one_percent_low_fps = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        null=True,
        blank=True,
    )

    score = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    max_temp_c = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    tags = models.ManyToManyField(
        WorkloadTag,
        related_name='benchmarks',
        blank=True,
    )

    notes = models.TextField(
        max_length=500,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f'{self.title} ({self.resolution})'

    def clean(self):
        super().clean()
        errors = {}

        if self.avg_fps is not None and self.avg_fps < 0:
            errors["avg_fps"] = "Average FPS cannot be negative."

        if self.one_percent_low_fps is not None and self.one_percent_low_fps < 0:
            errors["one_percent_low_fps"] = "1% low FPS cannot be negative."

        if (
            self.avg_fps is not None
            and self.one_percent_low_fps is not None
            and self.one_percent_low_fps > self.avg_fps
        ):
            raise ValidationError(
                {'one_percent_low_fps': '1% low FPS cannot exceed average FPS.'}
            )

        if errors:
            raise ValidationError(errors)

        if self.avg_fps is None and self.score is None:
            raise ValidationError(
                'Provide either average FPS or a benchmark score.'
            )

    def get_absolute_url(self):
        return reverse("benchmarks:detail", kwargs={"pk": self.pk})