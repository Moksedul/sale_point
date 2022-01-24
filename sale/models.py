from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.timezone import now

from setting.models import Product
from stock.models import StockInventory


class Order(models.Model):
    customer_name = models.CharField(max_length=500)
    phone_no = models.CharField(max_length=20)
    address = models.TextField(max_length=1000)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.FloatField(default=1)
    price = models.FloatField()
    buy_rate = models.FloatField(default=0)
    delivery_charge = models.FloatField(default=0)
    order_date = models.DateField(auto_now_add=True)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_updated_by')

    __prev_qty = None

    def __str__(self):
        return str(self.product)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__pev_qty = self.quantity

    def save(self, *args, **kwargs):
        inventory = StockInventory.objects.get(product=self.product)

        if str(self.quantity) != str(self.__pev_qty):
            inventory.available_quantity -= self.quantity
            inventory.sold_quantity += self.quantity
            inventory.save()
        super(Order, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        inventory = StockInventory.objects.get(product=self.product)
        inventory.available_quantity += self.quantity
        inventory.sold_quantity -= self.quantity
        inventory.save()
        super(Order, self).delete()

    @property
    def total_amount(self):
        total_amount = (self.quantity * self.price) + self.delivery_charge
        return total_amount

    @property
    def profit(self):
        total_amount = (self.quantity * self.price) + self.delivery_charge
        profit = total_amount - (self.buy_rate * self.quantity)
        return profit

    @staticmethod
    def get_absolute_url():
        return reverse('order-list')
