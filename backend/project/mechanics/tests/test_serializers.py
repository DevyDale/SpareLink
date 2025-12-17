from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile, MechanicBooking
from mechanics.serializers import MechanicSerializer, MechanicBookingSerializer

class MechanicSerializerTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.merchant = MerchantHub.objects.create(name='Hub', latitude=0, longitude=0)
        self.profile = MechanicProfile.objects.create(user=self.user, merchant_hub=self.merchant)

    def test_mechanic_serializer_output(self):
        serializer = MechanicSerializer(instance=self.profile)
        self.assertEqual(serializer.data['user']['username'], 'mech')


class MechanicBookingSerializerTest(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username='cust', password='pass', role='customer')
        self.merchant = MerchantHub.objects.create(name='Hub', latitude=0, longitude=0)
        self.mechanic_user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.profile = MechanicProfile.objects.create(user=self.mechanic_user, merchant_hub=self.merchant)
        self.booking = MechanicBooking.objects.create(
            customer=self.customer,
            merchant_hub=self.merchant,
            preferred_mechanic=self.mechanic_user,
            service_type='diagnosis',
            car_make_model='Toyota',
            car_issue='Engine',
            customer_location=(0, 0)
        )

    def test_booking_serializer_output(self):
        serializer = MechanicBookingSerializer(instance=self.booking)
        self.assertEqual(serializer.data['preferred_mechanic']['username'], 'mech')