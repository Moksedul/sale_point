from django.contrib.auth.models import User
from django.db import models
from django.utils.timezone import now

from setting.models import Product


class Supplier(models.Model):
    supplier_name = models.CharField(max_length=100)
    supplier_business_name = models.CharField(max_length=500)
    supplier_phone = models.CharField(max_length=20, null=True, blank=True)
    supplier_email = models.EmailField(null=True, blank=True)
    address = models.TextField(max_length=1000, null=True, blank=True)

    def __str__(self):
        return str(self.supplier_business_name) + '-' + str(self.supplier_name)

    class Meta:
        unique_together = ('supplier_business_name', 'supplier_phone',)


class Purchase(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    date = models.DateField(default=now)
    initial_payment = models.FloatField()
    remarks = models.CharField(max_length=1000, null=True, blank=True)
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                 related_name='purchase_added_by', blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                   related_name='purchase_updated_by', blank=True)
    added_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.supplier) + '-' + str(self.date)

    @property
    def purchase_items(self):
        purchase_items = PurchaseItem.objects.filter(purchase=self.pk)
        return purchase_items

    @property
    def total_amount(self):
        total_amount = 0
        for item in self.purchase_items:
            total_amount += item.amount
        return total_amount

    @property
    def paid_amount(self):
        return self.initial_payment

    @property
    def due(self):
        due = self.total_amount - self.paid_amount
        return due

    @property
    def all_item_synced(self):
        not_synced = self.purchase_items.filter(inventory_updated=False)
        if not_synced:
            return False
        else:
            return True


class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.FloatField()
    price = models.FloatField()
    inventory_updated = models.BooleanField(default=False)

    @property
    def amount(self):
        return self.price * self.quantity