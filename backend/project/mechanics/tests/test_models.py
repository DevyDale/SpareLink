from django.test import TestCase
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile, MechanicBooking


class MechanicProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.merchant = MerchantHub.objects.create(name='Hub', latitude=10.0, longitude=20.0)
        self.profile = MechanicProfile.objects.create(
            user=self.user,
            merchant_hub=self.merchant,
            avg_rating=4.5,
            total_jobs_completed=10,
            total_positive_reviews=8,
            total_negative_reviews=2
        )

    def test_str_method(self):
        self.assertIn(self.user.username, str(self.profile))
        self.assertIn(self.merchant.name, str(self.profile))

    def test_update_ai_grade(self):
        self.profile.update_ai_grade()
        self.assertIn(self.profile.ai_grade, ['highly_recommended', 'recommended', 'neutral', 'not_recommended'])


class MechanicBookingModelTest(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username='cust', password='pass', role='customer')
        self.merchant = MerchantHub.objects.create(name='Hub', latitude=10.0, longitude=20.0)
        self.mechanic_user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.mechanic_profile = MechanicProfile.objects.create(
            user=self.mechanic_user,
            merchant_hub=self.merchant
        )

    def test_clean_method_valid(self):
        booking = MechanicBooking(
            customer=self.customer,
            merchant_hub=self.merchant,
            preferred_mechanic=self.mechanic_user,
            assigned_mechanic=self.mechanic_user,
            service_type='diagnosis',
            car_make_model='Toyota',
            car_issue='Engine',
            customer_location=Point(20, 10, srid=4326)
        )
        booking.full_clean()  # Should not raise

    def test_clean_method_invalid_mechanic(self):
        other_merchant = MerchantHub.objects.create(name='Other Hub', latitude=0, longitude=0)
        other_user = User.objects.create_user(username='other', password='pass', role='mechanic')
        other_profile = MechanicProfile.objects.create(user=other_user, merchant_hub=other_merchant)
        booking = MechanicBooking(
            customer=self.customer,
            merchant_hub=self.merchant,
            preferred_mechanic=other_user,
            service_type='diagnosis',
            car_make_model='Toyota',
            car_issue='Engine',
            customer_location=Point(20, 10, srid=4326)
        )
        with self.assertRaises(ValidationError):
            booking.full_clean()