import os
import secrets
from datetime import datetime
from random import Random
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .management.commands.seed_demo_data import Command


class DemoCashierTests(TestCase):
    def test_cashier_business_access_without_admin(self):
        command = Command()
        command.now = datetime.now()
        command.start = command.now.date()
        command.rng = Random(1)
        password = secrets.token_urlsafe()
        with patch.dict(os.environ, DEMO_CASHIER_PASSWORD=password):
            command.setup_shop(extend=False)

        self.assertTrue(self.client.login(username="cashier", password=password))
        cashier = get_user_model().objects.get(username="cashier")
        self.assertFalse(cashier.is_staff)
        self.assertFalse(cashier.is_superuser)
        permissions = cashier.get_all_permissions()
        self.assertIn('crm.view_all_customers', permissions)
        self.assertIn('sale.view_all_orders', permissions)
        self.assertEqual(
            {perm.split(".")[0] for perm in permissions},
            {"crm", "finance", "purchase", "report", "sale", "setting", "stock"},
        )
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)
