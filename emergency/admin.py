from django.contrib import admin
from .models import (
    EmergencyRequest,
    Ambulance,
    LostFound,
    MedicalCamp
)


# =========================================================
# Emergency Request Admin
# =========================================================

@admin.register(EmergencyRequest)
class EmergencyRequestAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'phone',
        'request_type',
        'status',
        'assigned_ambulance',
        'created_at',
    )

    list_filter = (
        'request_type',
        'status',
        'created_at',
    )

    search_fields = (
        'name',
        'phone',
    )

    ordering = (
        '-created_at',
    )

    # Ambulance Assignment Automation

    def save_model(self, request, obj, form, change):

        # If emergency request is resolved,
        # make the assigned ambulance available again

        if obj.status == 'Resolved' and obj.assigned_ambulance:

            obj.assigned_ambulance.available = True
            obj.assigned_ambulance.save()

        # If ambulance is assigned,
        # make it unavailable and set status to Assigned

        elif obj.assigned_ambulance:

            obj.assigned_ambulance.available = False
            obj.assigned_ambulance.save()

            obj.status = 'Assigned'

        super().save_model(
            request,
            obj,
            form,
            change
        )


# =========================================================
# Ambulance Admin
# =========================================================

@admin.register(Ambulance)
class AmbulanceAdmin(admin.ModelAdmin):

    list_display = (
        'ambulance_number',
        'driver_name',
        'driver_phone',
        'available',
    )

    list_filter = (
        'available',
    )

    search_fields = (
        'ambulance_number',
        'driver_name',
        'driver_phone',
    )


# =========================================================
# Lost & Found Admin
# =========================================================

@admin.register(LostFound)
class LostFoundAdmin(admin.ModelAdmin):

    list_display = (
        'person_name',
        'age',
        'report_type',
        'location',
        'photo',
        'created_at',
    )

    list_filter = (
        'report_type',
        'created_at',
    )

    search_fields = (
        'person_name',
        'location',
        'description',
    )

    ordering = (
        '-created_at',
    )


# =========================================================
# Medical Camp Admin
# =========================================================

@admin.register(MedicalCamp)
class MedicalCampAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'address',
        'phone',
    )

    search_fields = (
        'name',
        'address',
    )