from django.contrib import admin

from .models import TuningProfile


@admin.register(TuningProfile)
class TuningProfileAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "build",
        "author",
        "cpu_boost_mhz",
        "gpu_core_mhz",
        "gpu_mem_mhz",
        "created_at",
    )
    list_filter = (
        "created_at",
    )

    search_fields = (
        "name",
        "build__title",
        "author__username",
        "notes"
    )
    readonly_fields = (
        "created_at",
    )