from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from django.core.exceptions import ValidationError

class UserModelTest(TestCase):

    def setUp(self):
        # Create a merchant hub without the 'city' field
        self.hub = MerchantHub.objects.create(
            owner=None,  # or create a User first if you want an owner
            company_name="Test Hub",
            address="123 Street",
            phone="08012345678"
        )

    def test_customer_creation_no_staff_id(self):
        user = User.objects.create(username="customer1", role="customer")
        user.save()
        self.assertIsNone(user.sparelink_staff_id)
        self.assertIsNone(user.staff_pin)

    def test_mechanic_creation_generates_staff_id_and_pin(self):
        user = User(username="mech1", role="mechanic", merchant_hub=self.hub)
        user.save()
        self.assertTrue(user.sparelink_staff_id.startswith("SPK"))
        self.assertEqual(len(user.staff_pin), 4)

    def test_staff_without_hub_raises_error(self):
        user = User(username="mech2", role="mechanic")
        with self.assertRaises(ValidationError):
            user.save()

    def test_str_method_for_staff_and_customer(self):
        staff = User(username="staff1", role="mechanic", merchant_hub=self.hub)
        staff.save()
        self.assertIn("SPK", str(staff))

        customer = User(username="cust1", role="customer")
        customer.save()
        self.assertIn("cust1", str(customer))