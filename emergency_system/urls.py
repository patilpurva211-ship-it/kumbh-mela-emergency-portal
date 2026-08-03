from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    # Django Admin
    path(
        'admin/',
        admin.site.urls
    ),

    # Emergency App URLs
    path(
        '',
        include('emergency.urls')
    ),

]


# =========================================================
# MEDIA FILES
# Used for Lost & Found uploaded photos
# =========================================================

if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )