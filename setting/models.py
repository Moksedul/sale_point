from django.db import models
from django.urls import reverse


class Business(models.Model):
    business_name = models.CharField(max_length=500)
    address = models.TextField(max_length=1000)
    phone_no = models.CharField(max_length=20)
    business_logo = models.ImageField(upload_to='business_logo', default='default.jpg')
    email = models.EmailField(max_length=254)

    def __str__(self):
        return str(self.business_name)


class Unit(models.Model):
    unit_name = models.CharField(max_length=15)

    def __str__(self):
        return str(self.unit_name)


class Currency(models.Model):
    currency_name = models.CharField(max_length=10)

    def __str__(self):
        return str(self.currency_name)


class Product(models.Model):
    product_name = models.CharField(unique=True, max_length=300)
    unit = models.ForeignKey(Unit, on_delete=models.SET_NULL, null=True)
    currency = models.ForeignKey(Currency, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return str(self.product_name)

    @staticmethod
    def get_absolute_url():
        return reverse('product-list')


class DeliveryVendor(models.Model):
    vendor_name = models.CharField(max_length=200)
    account_user = models.CharField(max_length=200, null=True, blank=True)
    account_pass = models.CharField(max_length=200, null=True, blank=True)
    account_manager_name = models.CharField(max_length=200, null=True, blank=True)
    account_manager_phone = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return str(self.vendor_name)


class Attribute(models.Model):
    attribute_name = models.CharField(max_length=50)

    def __str__(self):
        return self.attribute_name


class AttributeItem(models.Model):
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    attribute_value = models.CharField(max_length=50)

    def __str__(self):
        return str(self.attribute) + '-' + str(self.attribute_value)


class ProductAttribute(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    attributes =
