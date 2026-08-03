from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required

from .models import (
    EmergencyRequest,
    LostFound,
    MedicalCamp,
    Ambulance
)


# =========================================================
# Home Page
# =========================================================

def home(request):

    return render(
        request,
        'index.html'
    )


# =========================================================
# SOS Emergency
# =========================================================

def sos(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        phone = request.POST.get('phone')
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')

        EmergencyRequest.objects.create(
            name=name,
            phone=phone,
            request_type='SOS',
            latitude=latitude,
            longitude=longitude
        )

        messages.success(
            request,
            '🚨 SOS Request Sent Successfully! '
            'Emergency assistance has been notified.'
        )

        return redirect('home')

    return render(
        request,
        'sos.html'
    )


# =========================================================
# Ambulance Request
# =========================================================

def ambulance(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        phone = request.POST.get('phone')
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')

        EmergencyRequest.objects.create(
            name=name,
            phone=phone,
            request_type='Ambulance',
            latitude=latitude,
            longitude=longitude
        )

        messages.success(
            request,
            '🚑 Ambulance Request Sent Successfully! '
            'Emergency assistance has been notified.'
        )

        return redirect('home')

    return render(
        request,
        'ambulance.html'
    )


# =========================================================
# Lost & Found
# =========================================================

def lost_found(request):

    if request.method == 'POST':

        # Get form data
        person_name = request.POST.get('person_name')
        age = request.POST.get('age')
        description = request.POST.get('description')
        location = request.POST.get('location')
        report_type = request.POST.get('report_type')

        # Get uploaded photo
        photo = request.FILES.get('photo')

        # Save Lost & Found Report
        LostFound.objects.create(
            person_name=person_name,
            age=age,
            description=description,
            location=location,
            report_type=report_type,
            photo=photo
        )

        messages.success(
            request,
            '✅ Lost & Found Report Submitted Successfully! '
            'Admin has received your report.'
        )

        return redirect('home')

    return render(
        request,
        'lost_found.html'
    )


# =========================================================
# Medical Camp Finder
# =========================================================

def medical_camps(request):

    camps = MedicalCamp.objects.all()

    return render(
        request,
        'medical_camps.html',
        {
            'camps': camps
        }
    )


# =========================================================
# Admin Dashboard
# =========================================================

@staff_member_required(login_url='/admin/login/')
def dashboard(request):

    # Total Emergency Requests
    total_requests = EmergencyRequest.objects.count()

    # Total SOS Requests
    sos_requests = EmergencyRequest.objects.filter(
        request_type='SOS'
    ).count()

    # Total Ambulance Requests
    ambulance_requests = EmergencyRequest.objects.filter(
        request_type='Ambulance'
    ).count()

    # Pending Requests
    pending_requests = EmergencyRequest.objects.filter(
        status='Pending'
    ).count()

    # Assigned Requests
    assigned_requests = EmergencyRequest.objects.filter(
        status='Assigned'
    ).count()

    # Resolved Requests
    resolved_requests = EmergencyRequest.objects.filter(
        status='Resolved'
    ).count()

    # Available Ambulances
    available_ambulances = Ambulance.objects.filter(
        available=True
    ).count()

    # Total Ambulances
    total_ambulances = Ambulance.objects.count()

    # Lost & Found Reports
    lost_found_reports = LostFound.objects.count()

    # Medical Camps
    medical_camps_count = MedicalCamp.objects.count()

    # Emergency Requests with Location
    emergency_locations = EmergencyRequest.objects.exclude(
        latitude__isnull=True
    ).exclude(
        longitude__isnull=True
    ).exclude(
        latitude=''
    ).exclude(
        longitude=''
    )

    # Lost & Found Reports
    lost_found_people = LostFound.objects.all().order_by(
        '-created_at'
    )

    # Dashboard Context
    context = {
        'total_requests': total_requests,

        'sos_requests': sos_requests,

        'ambulance_requests': ambulance_requests,

        'pending_requests': pending_requests,

        'assigned_requests': assigned_requests,

        'resolved_requests': resolved_requests,

        'available_ambulances': available_ambulances,

        'total_ambulances': total_ambulances,

        'lost_found_reports': lost_found_reports,

        'medical_camps_count': medical_camps_count,

        'emergency_locations': emergency_locations,

        'lost_found_people': lost_found_people,
    }

    return render(
        request,
        'dashboard.html',
        context
    )