# delivery/models.py
from django.db import models  # Django base models
from django.contrib.gis.db import models as gis_models  # GIS fields
from accounts.models import User
from merchant.models import MerchantHub


class DeliveryProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='delivery_profile'
    )
    merchant_hub = models.ForeignKey(
        MerchantHub,
        on_delete=models.CASCADE,
        related_name='delivery_team'
    )
    vehicle_type = models.CharField(max_length=50)
    vehicle_plate = models.CharField(max_length=20)
    profile_picture = models.URLField(max_length=1024, blank=True, null=True)

    # GIS PointField — current location of the delivery rider
    current_location = gis_models.PointField(null=True, blank=True, srid=4326)
    last_seen = models.DateTimeField(null=True, blank=True)

    avg_rating = models.FloatField(default=0.0)
    total_deliveries = models.IntegerField(default=0)
    verified = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Delivery: {self.user.username}"