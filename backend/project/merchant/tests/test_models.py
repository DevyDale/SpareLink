from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub

class MerchantHubModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='merchant1', password='pass', role='merchant_admin', phone='08012345678')
        self.hub = MerchantHub.objects.create(
            owner=self.user,
            company_name="Test Hub",
            address="123 Test St",
            phone="08098765432",
            subscription_plan='pro'
        )

    def test_str_method(self):
        self.assertEqual(str(self.hub), "Test Hub")

    def test_save_updates_limits(self):
        self.hub.subscription_plan = 'enterprise'
        self.hub.save()
        self.assertEqual(self.hub.max_sales_reps, 200)
        self.assertEqual(self.hub.max_warehouse_staff, 500)
        self.assertEqual(self.hub.max_riders, 300)
        self.assertEqual(self.hub.max_mechanics, 500)