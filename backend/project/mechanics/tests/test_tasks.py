from django.test import TestCase
from accounts.models import User
from merchant.models import MerchantHub
from mechanics.models import MechanicProfile
from mechanics.tasks import update_all_mechanic_grades

class MechanicTasksTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='mech', password='pass', role='mechanic')
        self.merchant = MerchantHub.objects.create(name='Hub', latitude=0, longitude=0)
        self.profile = MechanicProfile.objects.create(
            user=self.user,
            merchant_hub=self.merchant,
            avg_rating=4.8,
            total_jobs_completed=60,
            total_positive_reviews=58,
            total_negative_reviews=2
        )

    def test_update_all_mechanic_grades_task(self):
        update_all_mechanic_grades()
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.ai_grade, 'highly_recommended')