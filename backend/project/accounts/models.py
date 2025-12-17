# accounts/models.py — FINAL USER MODEL (SPARELINK EMPIRE 2025)
from django.contrib.auth.models import AbstractUser
from django.contrib.gis.db import models as gis_models
from django.core.exceptions import ValidationError
from django.db import models
import random
import string


def generate_private_staff_id():
    """Generate unique 12–15 char staff ID: SPK9X7K4M2P8L"""
    while True:
        length = random.randint(12, 15)
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
        staff_id = f"SPK{code}"
        if not User.objects.filter(sparelink_staff_id=staff_id).exists():
            return staff_id


class User(AbstractUser):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('merchant_admin', 'Merchant Boss'),
        ('sales_rep', 'Sales Representative'),
        ('delivery_rider', 'Delivery Rider'),
        ('mechanic', 'Mechanic'),
    ]

    # Multi-role support - users can have multiple roles
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    additional_roles = models.JSONField(default=list, blank=True, help_text="Additional roles for multi-role users")
    
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    
    # Google OAuth fields
    google_id = models.CharField(max_length=255, unique=True, blank=True, null=True)
    auth_provider = models.CharField(max_length=20, default='email', choices=[
        ('email', 'Email/Password'),
        ('google', 'Google'),
        ('apple', 'Apple'),
    ])

    # GIS Location (for customers & riders)
    current_location = gis_models.PointField(srid=4326, null=True, blank=True)

    # Merchant staff assignment
    merchant_hub = models.ForeignKey(
        'merchant.MerchantHub',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='team_members'
    )

    # Private Staff Login System (Your Genius Idea — Kept & Upgraded)
    sparelink_staff_id = models.CharField(
        max_length=18,
        unique=True,
        blank=True,
        null=True,
        editable=False,
        db_index=True,
        help_text="Auto-generated: SPK9X7K4M2P8L"
    )

    staff_pin = models.CharField(
        max_length=4,
        blank=True,
        null=True,
        help_text="4-digit PIN for quick staff login"
    )

    # Profile
    profile_picture = models.URLField(max_length=500, blank=True, null=True)

    # Granular Permissions (Sales Reps & Riders)
    can_take_phone_orders = models.BooleanField(default=False)
    can_confirm_payments = models.BooleanField(default=False)
    can_assign_riders = models.BooleanField(default=False)
    can_edit_inventory = models.BooleanField(default=False)
    can_view_analytics = models.BooleanField(default=False)

    # Auto-set username to phone if empty
    def clean(self):
        if not self.username and self.phone:
            self.username = self.phone

    def save(self, *args, **kwargs):
        # Auto-clean
        self.clean()

        # STAFF: Auto-generate ID + PIN + activate
        if self.role in ['sales_rep', 'delivery_rider', 'mechanic']:
            if not self.merchant_hub:
                raise ValidationError("Staff must be assigned to a Merchant Hub.")

            if not self.sparelink_staff_id:
                self.sparelink_staff_id = generate_private_staff_id()
            if not self.staff_pin:
                self.staff_pin = ''.join(random.choices(string.digits, k=4))
            self.is_active = True

            # Default permissions for Sales Reps
            if self.role == 'sales_rep':
                self.can_take_phone_orders = True
                self.can_confirm_payments = True

        # NON-STAFF: Clear staff fields
        if self.role in ['customer', 'merchant_admin']:
            self.sparelink_staff_id = None
            self.staff_pin = None
            if self.role == 'customer':
                self.merchant_hub = None

        super().save(*args, **kwargs)

    def __str__(self):
        name = self.get_full_name() or self.phone or self.username
        role = self.get_role_display()
        if self.sparelink_staff_id:
            return f"{name} ({self.sparelink_staff_id}) • {role}"
        return f"{name} • {role}"

    # Helper Properties
    @property
    def is_merchant_staff(self):
        return self.role in ['merchant_admin', 'sales_rep']

    @property
    def is_rider(self):
        return self.role == 'delivery_rider'

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['-date_joined']