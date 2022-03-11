from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.timezone import now

from crm.models import Customer
from setting.models import Product
from stock.models import StockInventory, StockEntry


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, null=True, blank=True)
    delivery_charge = models.FloatField(default=0)
    discount = models.FloatField(default=0)
    advanced = models.FloatField(default=0)
    order_date = models.DateField(default=now)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_updated_by')

    # __prev_qty = None

    def __str__(self):
        return str(self.pk)

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.__pev_qty = self.quantity

    def save(self, *args, **kwargs):
        # inventory = StockInventory.objects.get(product=self.product)
        #
        # if str(self.quantity) != str(self.__pev_qty):
        #     inventory.available_quantity -= self.quantity
        #     inventory.sold_quantity += self.quantity
        #     inventory.save()
        super(Order, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        # inventory = StockInventory.objects.get(product=self.product)
        # inventory.available_quantity += self.quantity
        # inventory.sold_quantity -= self.quantity
        # inventory.save()
        super(Order, self).delete()

    @property
    def order_items(self):
        order_items = OrderItem.objects.filter(order_no=self.pk)
        return order_items

    @property
    def total_amount(self):
        total_amount = 0
        for item in self.order_items:
            total_amount += item.amount
        return total_amount

    @property
    def grand_total(self):
        grand_total = self.total_amount - self.advanced - self.discount + self.delivery_charge
        return grand_total

    @property
    def profit(self):
        # total_amount = (self.quantity * self.price) + self.delivery_charge
        # profit = total_amount - (self.buy_rate * self.quantity)
        return 0

    @staticmethod
    def get_absolute_url():
        return reverse('order-list')


class OrderItem(models.Model):
    order_no = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_stock = models.ForeignKey(StockEntry, on_delete=models.PROTECT, null=True)
    quantity = models.FloatField()
    price = models.FloatField()

    @property
    def amount(self):
        return self.price * self.quantity

