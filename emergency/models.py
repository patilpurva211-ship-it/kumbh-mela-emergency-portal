from django.db import models


class EmergencyRequest(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Assigned', 'Assigned'),
        ('Resolved', 'Resolved'),
    ]

    REQUEST_TYPE_CHOICES = [
        ('Ambulance', 'Ambulance Request'),
    ]

    PRIORITY_CHOICES = [
        ('Critical', '🔴 Critical'),
        ('Serious', '🟠 Serious'),
        ('Normal', '🟢 Normal'),
    ]

    name = models.CharField(
        max_length=100
    )

    phone = models.CharField(
        max_length=15
    )

    request_type = models.CharField(
        max_length=20,
        choices=REQUEST_TYPE_CHOICES,
        default='Ambulance'
    )

    # User's Emergency Description
    description = models.TextField(
        blank=True
    )

    # AI Emergency Priority
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='Normal'
    )

    latitude = models.CharField(
        max_length=50,
        blank=True
    )

    longitude = models.CharField(
        max_length=50,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    assigned_ambulance = models.ForeignKey(
        'Ambulance',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='emergency_requests'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.request_type} - {self.name}"


class Ambulance(models.Model):

    ambulance_number = models.CharField(
        max_length=50
    )

    driver_name = models.CharField(
        max_length=100
    )

    driver_phone = models.CharField(
        max_length=15
    )

    available = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.ambulance_number


class LostFound(models.Model):

    TYPE_CHOICES = [
        ('Lost', 'Lost Person'),
        ('Found', 'Found Person'),
    ]

    person_name = models.CharField(
        max_length=100
    )

    age = models.IntegerField()

    description = models.TextField()

    location = models.CharField(
        max_length=200
    )

    report_type = models.CharField(
        max_length=10,
        choices=TYPE_CHOICES
    )

    # Photo of Lost or Found Person
    photo = models.ImageField(
        upload_to='lost_found/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.person_name


class MedicalCamp(models.Model):

    name = models.CharField(
        max_length=100
    )

    address = models.CharField(
        max_length=200
    )

    phone = models.CharField(
        max_length=15
    )

    latitude = models.CharField(
        max_length=50
    )

    longitude = models.CharField(
        max_length=50
    )

    def __str__(self):
        return self.name