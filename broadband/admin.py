from django.contrib import admin

from .models import (
    Plan,
    Provider,
    ServiceArea,
    PlanAreaAvailability,
)


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "is_active",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "name",
    )


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "provider",
        "monthly_price",
        "speed_mbps",
        "is_active",
    )

    list_filter = (
        "provider",
        "is_active",
    )

    search_fields = (
        "name",
        "provider__name",
    )


@admin.register(ServiceArea)
class ServiceAreaAdmin(admin.ModelAdmin):

    list_display = (
        "city",
        "state",
        "provider",
        "is_active",
    )

    list_filter = (
        "state",
        "provider",
        "is_active",
    )

    search_fields = (
        "city",
        "state",
        "provider__name",
    )


@admin.register(PlanAreaAvailability)
class PlanAreaAvailabilityAdmin(admin.ModelAdmin):

    list_display = (
        "plan",
        "service_area",
        "is_active",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "is_active",
        "service_area__state",
        "service_area__provider",
    )

    search_fields = (
        "plan__name",
        "service_area__city",
        "service_area__state",
        "service_area__provider__name",
    )