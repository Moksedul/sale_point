from django.contrib.auth.models import User
from django.db import models
from django.db.models.functions import Now

from setting.models import Product


class Order(models.Model):
    customer_name = models.CharField(max_length=500)
    phone_no = models.CharField(max_length=20)
    address = models.TextField(max_length=1000)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.FloatField()
    rate = models.FloatField()
    delivery_charge = models.FloatField()
    order_date = models.DateField(default=Now)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_updated_by')

    def __str__(self):
        return str(self.product)
