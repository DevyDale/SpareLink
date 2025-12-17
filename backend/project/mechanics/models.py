# mechanics/models.py — FINAL 2025 NIGERIA (CUSTOMER CHOOSES MECHANIC)
from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from accounts.models import User
from merchant.models import MerchantHub


class MechanicProfile(models.Model):
    EXPERTISE_CHOICES = [
        ('engine', 'Engine Overhaul'),
        ('electrical', 'Electrical & AC'),
        ('suspension', 'Suspension & Brakes'),
        ('tyres', 'Tyres & Alignment'),
        ('scanning', 'Computer Scanning'),
        ('general', 'General Repairs'),
        ('towing', 'Towing & Recovery'),
        ('battery', 'Battery Service'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='mechanic_profile'
    )
    merchant_hub = models.ForeignKey(
        MerchantHub,
        on_delete=models.CASCADE,
        related_name='mechanics'
    )

    expertise = models.CharField(max_length=20, choices=EXPERTISE_CHOICES, default='general')
    years_experience = models.PositiveIntegerField(default=0)

    # LIVE STATUS
    status = models.CharField(
        max_length=20,
        choices=[
            ('off_duty', 'Off Duty'),
            ('on_duty', 'On Duty'),
            ('on_job', 'On Job'),
            ('on_break', 'On Break'),
        ],
        default='off_duty'
    )
    current_location = gis_models.PointField(null=True, blank=True, srid=4326)
    last_location_update = models.DateTimeField(auto_now=True)

    # AI GRADING
    ai_grade = models.CharField(
        max_length=20,
        choices=[
            ('highly_recommended', 'Highly Recommended'),
            ('recommended', 'Recommended'),
            ('neutral', 'Neutral'),
            ('not_recommended', 'Not Recommended'),
        ],
        default='neutral'
    )

    # STATS
    avg_rating = models.FloatField(default=0.0)
    total_jobs_completed = models.PositiveIntegerField(default=0)
    total_positive_reviews = models.PositiveIntegerField(default=0)
    total_negative_reviews = models.PositiveIntegerField(default=0)

    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-avg_rating']
        constraints = [
            models.CheckConstraint(
                check=models.Q(merchant_hub__isnull=False),
                name='mechanic_must_have_merchant'
            )
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} → {self.merchant_hub.name}"

    def update_ai_grade(self):
        pos = self.total_positive_reviews
        neg = self.total_negative_reviews
        total = pos + neg if (pos + neg) > 0 else 1
        score = (pos / total) * 100

        if self.avg_rating >= 4.7 and score >= 92 and self.total_jobs_completed >= 50:
            self.ai_grade = 'highly_recommended'
        elif self.avg_rating >= 4.3 and score >= 75:
            self.ai_grade = 'recommended'
        elif score <= 40:
            self.ai_grade = 'not_recommended'
        else:
            self.ai_grade = 'neutral'
        self.save(update_fields=['ai_grade'])


class MechanicBooking(models.Model):
    SERVICE_TYPE_CHOICES = [
        ('at_workshop', 'Bring Car to Workshop'),
        ('on_site', 'Mechanic Comes to You'),
        ('emergency_breakdown', 'Emergency Roadside Rescue'),
        ('diagnosis', 'Diagnosis Only'),
        ('tyre_service', 'Tyre Replacement'),
        ('battery_service', 'Battery Jumpstart/Replacement'),
        ('towing', 'Towing Service'),
    ]

    # NEW STATUS FLOW — CUSTOMER CHOOSES → MECHANIC ACCEPTS/DECLINES
    STATUS_CHOICES = [
        ('requested', 'Customer Requested Mechanic'),           # Customer picked this mechanic
        ('en_route', 'Mechanic Accepted – On The Way'),
        ('declined_by_mechanic', 'Mechanic Declined'),           # Mechanic said NO
        ('arrived', 'Mechanic Arrived'),
        ('in_progress', 'Work in Progress'),
        ('completed', 'Job Completed'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mechanic_bookings')
    merchant_hub = models.ForeignKey(MerchantHub, on_delete=models.CASCADE, related_name='mechanic_bookings')

    # Customer picks who they want
    preferred_mechanic = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='preferred_mechanic_requests',
        limit_choices_to={'mechanic_profile__merchant_hub': models.F('merchant_hub')}
    )

    # Only filled when mechanic ACCEPTS
    assigned_mechanic = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='assigned_mechanic_jobs',
        limit_choices_to={'mechanic_profile__merchant_hub': models.F('merchant_hub')}
    )

    service_type = models.CharField(max_length=30, choices=SERVICE_TYPE_CHOICES)
    car_make_model = models.CharField(max_length=100)
    car_issue = models.TextField()
    customer_location = gis_models.PointField(srid=4326)
    customer_address = models.TextField(blank=True)

    # No price shown in emergency
    quoted_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    payment_method = models.CharField(max_length=20, default='cash_on_service', choices=[
        ('prepaid', 'Paid to Workshop'),
        ('cash_on_service', 'Cash on Completion'),
    ])

    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='requested')
    is_emergency = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                check=models.Q(merchant_hub__isnull=False),
                name='booking_must_have_merchant'
            )
        ]

    def __str__(self):
        return f"#{self.id} {self.get_status_display()} – {self.car_make_model}"

    def clean(self):
        if self.preferred_mechanic and self.preferred_mechanic.mechanic_profile.merchant_hub != self.merchant_hub:
            raise ValidationError("Preferred mechanic must be from the same workshop.")
        if self.assigned_mechanic and self.assigned_mechanic.mechanic_profile.merchant_hub != self.merchant_hub:
            raise ValidationError("Assigned mechanic must be from the same workshop.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)