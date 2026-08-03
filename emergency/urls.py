from django.urls import path

from . import views


urlpatterns = [

    # =====================================================
    # HOME PAGE
    # =====================================================

    path(
        '',
        views.home,
        name='home'
    ),


    # =====================================================
    # AMBULANCE REQUEST
    # =====================================================

    path(
        'ambulance/',
        views.ambulance,
        name='ambulance'
    ),


    # =====================================================
    # FIRST AID GUIDE
    # =====================================================

    path(
        'first-aid/',
        views.first_aid,
        name='first_aid'
    ),


    # =====================================================
    # LOST & FOUND
    # =====================================================

    path(
        'lost-found/',
        views.lost_found,
        name='lost_found'
    ),


    # =====================================================
    # MEDICAL CAMPS
    # =====================================================

    path(
        'medical-camps/',
        views.medical_camps,
        name='medical_camps'
    ),


    # =====================================================
    # ADMIN DASHBOARD
    # =====================================================

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

]