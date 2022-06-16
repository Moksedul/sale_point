from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

from django.utils.timezone import now

from purchase.models import PurchaseItem
from setting.models import Product


class StockEntry(models.Model):
    purchase_item = models.ForeignKey(PurchaseItem, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    model = models.CharField(max_length=50, default='N/A')
    color = models.CharField(max_length=50, default='N/A')
    quantity = models.FloatField()
    buying_rate = models.FloatField()
    min_sale_rate = models.FloatField()
    date_added = models.DateField(default=now)
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_updated_by')
    time_updated = models.DateTimeField(auto_now=True)
    time_stamp = models.DateTimeField(auto_now_add=True)
    sold = models.BooleanField(default=False)
    remaining_qty = models.FloatField(null=True, blank=True)

    __pev_qty = None

    def __str__(self):
        return str(self.product) + '-' + str(self.min_sale_rate)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__pev_qty = self.quantity

    def save(self, *args, **kwargs):
        inventory = StockInventory.objects.get(product=self.product)
        if not self.__pev_qty:
            inventory.available_quantity += self.quantity
            inventory.buy_quantity += self.quantity
            inventory.save()
        else:
            prev_qty = self.__pev_qty
            if self.quantity != prev_qty:
                difference = self.quantity - prev_qty
                inventory.available_quantity += difference
                inventory.buy_quantity += difference
                inventory.save()

        super(StockEntry, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        super(StockEntry, self).delete()
        inventory = StockInventory.objects.get(product=self.product)
        inventory.available_quantity -= self.quantity
        inventory.buy_quantity -= self.quantity
        inventory.save()

    @staticmethod
    def get_absolute_url():
        return reverse('stock-list')


class StockInventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    buy_quantity = models.FloatField(default=0)
    sold_quantity = models.FloatField(default=0)
    available_quantity = models.FloatField(default=0)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.product)
