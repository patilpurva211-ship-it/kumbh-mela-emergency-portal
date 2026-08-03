from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('sos/', views.sos, name='sos'),

    path('ambulance/', views.ambulance, name='ambulance'),

    path('lost-found/', views.lost_found, name='lost_found'),

    path('medical-camps/', views.medical_camps, name='medical_camps'),

    path('dashboard/', views.dashboard, name='dashboard'),
]