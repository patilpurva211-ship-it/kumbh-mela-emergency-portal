```python
from django.contrib import admin

from .models import (
    EmergencyRequest,
    Ambulance,
    LostFound,
    MedicalCamp
)


# =========================================================
# EMERGENCY REQUEST ADMIN
# =========================================================

@admin.register(EmergencyRequest)
class EmergencyRequestAdmin(admin.ModelAdmin):

    # Dashboard मध्ये दिसणारे columns
    list_display = (
        'id',
        'name',
        'phone',
        'request_type',
        'priority',
        'status',
        'assigned_ambulance',
        'created_at',
    )

    # Filter options
    list_filter = (
        'priority',
        'status',
        'request_type',
        'created_at',
    )

    # Search
    search_fields = (
        'name',
        'phone',
        'description',
    )

    # Admin मध्ये priority आणि status direct change करता येईल
    list_editable = (
        'priority',
        'status',
        'assigned_ambulance',
    )

    # Newest requests first
    ordering = (
        '-created_at',
    )


# =========================================================
# AMBULANCE ADMIN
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

    list_editable = (
        'available',
    )


# =========================================================
# LOST & FOUND ADMIN
# =========================================================

@admin.register(LostFound)
class LostFoundAdmin(admin.ModelAdmin):

    list_display = (
        'person_name',
        'age',
        'location',
        'report_type',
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
# MEDICAL CAMP ADMIN
# =========================================================

@admin.register(MedicalCamp)
class MedicalCampAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'address',
        'phone',
        'latitude',
        'longitude',
    )

    search_fields = (
        'name',
        'address',
        'phone',
    )
```
