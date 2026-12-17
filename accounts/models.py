from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=80, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    favorite_platform = models.CharField(max_length=50, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
    )

    def __str__(self):
        if self.display_name:
            return self.display_name
        if self.user_id:
            return self.user.username
        return f"Profile #{self.pk}" if self.pk else "Unsaved Profile"



