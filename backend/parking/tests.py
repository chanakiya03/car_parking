from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from .views import calculate_bill

class BillingTestCase(TestCase):
    def test_calculate_bill_one_hour(self):
        """Test billing for exactly 1 hour or less."""
        entry = timezone.now()
        # 30 mins
        exit_time = entry + timedelta(minutes=30)
        _, amount = calculate_bill(entry, exit_time)
        self.assertEqual(amount, 20)  # Min 1 hour = 20
        
        # 60 mins
        exit_time = entry + timedelta(hours=1)
        _, amount = calculate_bill(entry, exit_time)
        self.assertEqual(amount, 20)

    def test_calculate_bill_multiple_hours(self):
        """Test billing for multiple hours (ceil)."""
        entry = timezone.now()
        # 1 hour 5 mins -> should charge 2 hours
        exit_time = entry + timedelta(hours=1, minutes=5)
        _, amount = calculate_bill(entry, exit_time)
        self.assertEqual(amount, 40)
        
        # 3 hours
        exit_time = entry + timedelta(hours=3)
        _, amount = calculate_bill(entry, exit_time)
        self.assertEqual(amount, 60)
