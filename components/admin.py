from django.contrib import admin

from .models import Components


@admin.register(Components)
class ComponentsAdmin(admin.ModelAdmin):
    list_display = (
        'brand',
        'model',
        'category',
        'tdp_watts',
        'created_by'
    )

    list_filter = (
        'category',
        'brand',
    )

    search_fields = (
        'brand',
        'model',
        'spec_summary',
        'created_by__username'
    )

