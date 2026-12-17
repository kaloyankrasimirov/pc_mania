from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.urls import reverse


class Build(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='builds'
    )

    title = models.CharField(
        max_length=100,
    )

    description = models.TextField(
        max_length=1000,
        blank=True,
    )

    components = models.ManyToManyField(
        'components.Components',
        related_name='builds',
        blank=True,
    )

    is_public = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    photo = models.ImageField(
        upload_to='builds/',
        blank=True,
        null=True,
    )

    def clean(self):
        super().clean()
        if len(self.title.strip()) < 3:
            raise ValidationError({"title": "Build title must be at least 3 characters."})

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("builds:detail", kwargs={"pk": self.pk})