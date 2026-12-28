from django.contrib.auth.models import Group, Permission, User
from django.test import TestCase
from django.urls import reverse

from crm.models import Customer
from .models import Order


class RecordVisibilityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('seller')
        other = User.objects.create_user('other')
        self.customer = Customer.objects.create(name='Nadia', phone_no='123', added_by=other)
        self.order = Order.objects.create(customer=self.customer, added_by=other)
        self.client.force_login(self.user)

    def test_all_customers_does_not_grant_all_orders(self):
        lookup = reverse('select-customer')
        params = {'phone_no': '123'}
        self.assertEqual(self.client.get(lookup, params).json(), {})
        self.user.user_permissions.add(Permission.objects.get(codename='view_all_customers'))
        self.assertContains(self.client.get(reverse('customer-list')), 'Nadia')
        self.assertEqual(self.client.get(lookup, params).json()['customer_name'], 'Nadia')
        self.assertNotContains(self.client.get(reverse('order-list')), 'Nadia')
        invoice = self.client.get(reverse('invoice', args=[self.order.pk]))
        self.assertFalse(invoice.context['orders'].exists())

    def test_group_can_read_all_orders_without_editing_or_admin(self):
        group = Group.objects.create(name='Reviewers')
        group.permissions.add(Permission.objects.get(codename='view_all_orders'))
        self.user.groups.add(group)
        response = self.client.get(reverse('order-list'), {'filter': 'Nadia'})
        self.assertContains(response, 'Nadia')
        self.assertNotContains(response, 'title="Update Order"')
        self.assertEqual(self.client.get(reverse('customer-list')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)
        for name in ('update-order', 'update-order-after-confirmed', 'confirm-order', 'delete-order'):
            self.assertEqual(self.client.get(reverse(name, args=[self.order.pk])).status_code, 404)
        invoice = self.client.get(reverse('invoice', args=[self.order.pk]))
        self.assertQuerySetEqual(invoice.context['orders'], [self.order])
