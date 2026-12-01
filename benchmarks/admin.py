from django.contrib import admin

from .models import BenchmarkResult, WorkloadTag


@admin.register(WorkloadTag)
class WorkloadTagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(BenchmarkResult)
class BenchmarkResultAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "build",
        "author",
        "resolution",
        "avg_fps",
        "one_percent_low_fps",
        "score",
        "max_temp_c",
        "created_at",
    )

    list_filter = (
        "resolution",
        "tags",
        "created_at"
    )

    search_fields = (
        "title",
        "build__title",
        "author__username",
        "notes"
    )

    filter_horizontal = (
        "tags",
    )

    readonly_fields = (
        "created_at",
    )