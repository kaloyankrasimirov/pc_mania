from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "display_name",
        "favorite_platform",
        "updated_at"
    )

    list_filter = (
        "favorite_platform",
        "updated_at"
    )

    search_fields = (
        "user__username",
        "user__email",
        "display_name",
        "bio")
    readonly_fields = (
        "updated_at",
    )