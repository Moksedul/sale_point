from django.db import models
from django.urls import reverse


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
