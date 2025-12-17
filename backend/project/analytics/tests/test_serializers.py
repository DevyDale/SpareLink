from django.test import TestCase
from analytics.models import MerchantAnalytics, MechanicAnalytics, DeliveryAnalytics
from analytics.serializers import MerchantAnalyticsSerializer, MechanicAnalyticsSerializer, DeliveryAnalyticsSerializer
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile
from delivery.models import DeliveryProfile

class AnalyticsSerializersTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='merchant1', password='test1234')
        self.merchant_hub = MerchantHub.objects.create(owner=self.user, company_name='Shop1', address='Addr', city='City', phone='08012345678')
        self.merchant_analytics = MerchantAnalytics.objects.create(merchant_hub=self.merchant_hub, total_revenue=1000, total_orders=5)

        self.mechanic_user = User.objects.create_user(username='mechanic1', password='test1234')
        self.mechanic_profile = MechanicProfile.objects.create(user=self.mechanic_user)
        self.mechanic_analytics = MechanicAnalytics.objects.create(mechanic=self.mechanic_profile, total_jobs=10, avg_rating=4.5)

        self.delivery_user = User.objects.create_user(username='delivery1', password='test1234')
        self.delivery_profile = DeliveryProfile.objects.create(user=self.delivery_user)
        self.delivery_analytics = DeliveryAnalytics.objects.create(delivery_person=self.delivery_profile, total_deliveries=8, avg_rating=4.2)

    def test_merchant_serializer_data(self):
        serializer = MerchantAnalyticsSerializer(self.merchant_analytics)
        self.assertEqual(serializer.data['total_revenue'], '1000.00')
        self.assertEqual(serializer.data['total_orders'], 5)

    def test_mechanic_serializer_data(self):
        serializer = MechanicAnalyticsSerializer(self.mechanic_analytics)
        self.assertEqual(serializer.data['total_jobs'], 10)
        self.assertEqual(serializer.data['avg_rating'], 4.5)

    def test_delivery_serializer_data(self):
        serializer = DeliveryAnalyticsSerializer(self.delivery_analytics)
        self.assertEqual(serializer.data['total_deliveries'], 8)
        self.assertEqual(serializer.data['avg_rating'], 4.2)