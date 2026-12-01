from django.contrib import admin

from .models import Build


@admin.register(Build)
class BuildAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "owner",
        "is_public",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_public",
        "created_at",
        "updated_at"
    )

    search_fields = (
        "title",
        "description",
        "owner__username"
    )

    filter_horizontal = (
        "components",
    )

    readonly_fields = (
        "created_at",
        "updated_at"
    )