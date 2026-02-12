from django.test import TestCase
from .models import Account

class AccountModelTest(TestCase):
    def test_create_account(self):
        account = Account.objects.create(name="Test User", balance=1000)
        self.assertEqual(account.name, "Test User")
        self.assertEqual(account.balance, 1000)
        self.assertIsNotNone(account.created_at)
        self.assertIsNotNone(account.updated_at)
