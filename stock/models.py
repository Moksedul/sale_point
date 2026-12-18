from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

from django.utils.timezone import now

from purchase.models import PurchaseItem
from setting.models import Product


class StockEntry(models.Model):
    purchase_item = models.OneToOneField(PurchaseItem, on_delete=models.CASCADE, null=True, blank=True)
    min_sale_rate = models.FloatField()
    max_sale_rate = models.FloatField(default=0)
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True, blank=True, related_name='stock_updated_by')
    time_updated = models.DateTimeField(auto_now=True)
    time_stamp = models.DateTimeField(auto_now_add=True)
    remaining_qty = models.FloatField(null=True, blank=True)

    def __str__(self):
        return str(self.purchase_item.product) + '-' + str(self.min_sale_rate) + '|' + str(self.remaining_qty)

    @property
    def real_time_quantity(self):
        from sale.models import OrderItem
        # Pending orders reserve stock. Returns and cancellations release it.
        reserved = OrderItem.objects.filter(
            product_stock=self, order_no__canceled=False, order_no__returned=False,
        ).aggregate(quantity=models.Sum('quantity', default=0))
        return self.purchase_item.quantity - reserved['quantity']

    def save(self, *args, **kwargs):
        purchase_item = PurchaseItem.objects.get(id=self.purchase_item.id)
        if not purchase_item.inventory_updated:
            inventory = StockInventory.objects.get(product=purchase_item.product)
            inventory.buy_quantity += purchase_item.quantity
            inventory.save()
            purchase_item.inventory_updated = True
            purchase_item.save()

        super(StockEntry, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        purchase_item = PurchaseItem.objects.get(id=self.purchase_item.id)
        if purchase_item.inventory_updated:
            inventory = StockInventory.objects.get(product=purchase_item.product)
            inventory.buy_quantity -= purchase_item.quantity
            inventory.save()
            purchase_item.inventory_updated = False
            purchase_item.save()

        super(StockEntry, self).delete()

    @staticmethod
    def get_absolute_url():
        return reverse('stock-list')


class StockInventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    buy_quantity = models.FloatField(default=0)
    sold_quantity = models.FloatField(default=0)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.product)

    @property
    def available_quantity(self):
        available_qty = self.buy_quantity - self.sold_quantity

        return available_qty
