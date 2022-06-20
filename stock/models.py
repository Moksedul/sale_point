from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

from django.utils.timezone import now

from purchase.models import PurchaseItem
from setting.models import Product


class StockEntry(models.Model):
    purchase_item = models.OneToOneField(PurchaseItem, on_delete=models.CASCADE, null=True, blank=True)
    min_sale_rate = models.FloatField()
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_updated_by')
    time_updated = models.DateTimeField(auto_now=True)
    time_stamp = models.DateTimeField(auto_now_add=True)
    remaining_qty = models.FloatField(null=True, blank=True)

    def __str__(self):
        return str(self.purchase_item.product) + '-' + str(self.min_sale_rate)

    def save(self, *args, **kwargs):
        inventory = StockInventory.objects.get(product=self.purchase_item.product)
        inventory.available_quantity += self.purchase_item.quantity
        inventory.buy_quantity += self.purchase_item.quantity
        inventory.save()

        super(StockEntry, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        super(StockEntry, self).delete()
        inventory = StockInventory.objects.get(product=self.purchase_item.product)
        inventory.available_quantity -= self.purchase_item.quantity
        inventory.buy_quantity -= self.purchase_item.quantity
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
