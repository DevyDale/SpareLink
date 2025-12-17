from django.test import TestCase
from analytics.models import MerchantAnalytics, MechanicAnalytics, DeliveryAnalytics
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile
from delivery.models import DeliveryProfile

class AnalyticsModelsTestCase(TestCase):

    def setUp(self):
        # Create User and MerchantHub
        self.user = User.objects.create_user(username='merchant1', password='test1234')
        self.merchant_hub = MerchantHub.objects.create(owner=self.user, company_name='Shop1', address='Addr', city='City', phone='08012345678')

        # Create MerchantAnalytics
        self.merchant_analytics = MerchantAnalytics.objects.create(merchant_hub=self.merchant_hub, total_revenue=1000, total_orders=5)

        # Create MechanicProfile and MechanicAnalytics
        self.mechanic_user = User.objects.create_user(username='mechanic1', password='test1234')
        self.mechanic_profile = MechanicProfile.objects.create(user=self.mechanic_user)
        self.mechanic_analytics = MechanicAnalytics.objects.create(mechanic=self.mechanic_profile, total_jobs=10, avg_rating=4.5)

        # Create DeliveryProfile and DeliveryAnalytics
        self.delivery_user = User.objects.create_user(username='delivery1', password='test1234')
        self.delivery_profile = DeliveryProfile.objects.create(user=self.delivery_user)
        self.delivery_analytics = DeliveryAnalytics.objects.create(delivery_person=self.delivery_profile, total_deliveries=8, avg_rating=4.2)

    def test_merchant_analytics_str(self):
        self.assertEqual(str(self.merchant_analytics), f"Analytics for {self.merchant_hub.owner.username}")

    def test_mechanic_analytics_str(self):
        self.assertEqual(str(self.mechanic_analytics), f"Analytics for {self.mechanic_profile.user.username}")

    def test_delivery_analytics_str(self):
        self.assertEqual(str(self.delivery_analytics), f"Analytics for {self.delivery_profile.user.username}")