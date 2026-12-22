from datetime import date, timedelta

from django.contrib.auth.models import Permission, User
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.test import TestCase
from django.urls import reverse

from finance.models import Expanse
from sale.models import Order, OrderItem, OrderPayment, OrderRefund
from setting.models import Product


class DashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('dashboard')
        cls.manager = User.objects.create_user('manager')
        cls.manager.user_permissions.add(Permission.objects.get(
            content_type__app_label='report', codename='view_orderreport',
        ))

    def setUp(self):
        self.client.force_login(self.manager)

    def test_permissions(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, reverse('new-order'))
        self.assertNotContains(response, reverse('order-list'))
        self.client.force_login(User.objects.create_user('seller'))
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_dashboard_assets_are_linked_and_discoverable(self):
        response = self.client.get(self.url)
        for path in ('report/dashboard.css', 'report/dashboard.js'):
            with self.subTest(path=path):
                self.assertContains(response, static(path))
                self.assertIsNotNone(finders.find(path))

    def test_dashboard_uses_shared_layout(self):
        response = self.client.get(self.url)
        for template in ('main/base.html', 'main/side_menu.html', 'main/footer.html'):
            self.assertTemplateUsed(response, template)
        self.assertContains(response, 'Business Insight')
        self.assertContains(response, 'id="chart"')
        self.assertContains(response, 'id="sidebar"', count=1)

    def test_chart_and_totals_do_not_duplicate_payments_or_delivery(self):
        day = date.today()
        sale, *_ = Order.objects.bulk_create([
            Order(order_date=day, confirmed=True, delivery_charge=15, delivery_charge_paid=8, discount=5),
            Order(order_date=day, confirmed=True, canceled=True, delivery_charge=100),
            Order(order_date=day, confirmed=True, returned=True, delivery_charge=200),
            Order(order_date=day),
            Order(order_date=day - timedelta(days=1), confirmed=True, delivery_charge=50),
        ])
        product = Product.objects.create(product_name='Cup', barcode='123')
        for amount in (30, 40):
            OrderItem.objects.create(order_no=sale, product=product, price=amount, quantity=2)
            OrderPayment.objects.create(order=sale, paid_amount=amount)
        OrderRefund.objects.create(order=sale, refund_amount=10)
        Expanse.objects.create(date=day, amount=25)
        response = self.client.post(self.url, {'date_from': day, 'date_to': day})
        data = response.context
        self.assertEqual(data['sales'], [
            {'date': day, 'orders': 1, 'invoiced': 150, 'received': 60, 'profit': 142},
        ])
        self.assertEqual(data['order_info'], {
            'total': 1, 'all_orders': 4, 'pending_orders': 1, 'canceled': 1, 'returned': 1,
            'order_total_receivable': 150, 'order_total_received': 60,
        })
        self.assertEqual(data['over_all_profit'], 117)

    def test_empty_date_ranges_and_presets(self):
        for preset, days in [('', 31), ('week', 7), ('year', 365)]:
            with self.subTest(preset=preset):
                response = self.client.get(self.url, {'period': preset})
                self.assertContains(response, 'No recent orders')
                data = response.context
                self.assertEqual((data['date_to'] - data['date_from']).days, days - 1)
                self.assertEqual(data['sales'], [])
                self.assertIsNone(data['margin'])

    def test_reversed_dates_show_error(self):
        response = self.client.post(self.url, {'date_from': '2025-03-02', 'date_to': '2025-03-01'})
        self.assertContains(response, 'Choose a valid start and end date')
