from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from .models import Customer


class CustomerListTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('customer-list')
        cls.staff = User.objects.create_user('manager', is_staff=True)
        cls.seller = User.objects.create_user('seller')
        view = Permission.objects.get(content_type__app_label='crm', codename='view_customer')
        cls.staff.user_permissions.add(view)
        cls.seller.user_permissions.add(view)
        cls.customer = Customer.objects.create(
            name='Nadia Hasan', phone_no='01999000101', email='nadia@example.com',
            address='Dhanmondi, Dhaka', added_by=cls.seller,
        )
        cls.other = Customer.objects.create(
            name='Anika Alam', phone_no='01999000102', address='Mirpur, Dhaka', added_by=cls.staff,
        )

    def test_login_and_view_permission_required(self):
        self.assertRedirects(self.client.get(self.url), f"{reverse('login')}?next={self.url}")
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertNotContains(self.client.get(reverse('main-home')), self.url)

    def test_seller_search_is_limited_to_own_customers(self):
        self.client.force_login(self.seller)
        response = self.client.get(self.url, {'filter': 'Dhaka'})
        self.assertContains(response, self.customer.phone_no)
        self.assertNotContains(response, self.other.phone_no)
        self.assertContains(self.client.get(self.url, {'filter': 'Mirpur'}), 'No customers match')

    def test_staff_can_search_all_customers(self):
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse('main-home')), self.url)
        self.assertContains(self.client.get(self.url), self.other.phone_no)
        for term in [' HASAN ', '000101', 'nadia@', 'Dhanmondi']:
            with self.subTest(term=term):
                response = self.client.get(self.url, {'filter': term})
                self.assertQuerySetEqual(response.context['customer_list'], [self.customer])
