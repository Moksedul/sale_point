from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver

from setting.models import Product
from .models import StockInventory, StockEntry


# for signal function execution please add below function under AppConfig class in app.py
# def ready(self):
#         import user.signals


@receiver(post_save, sender=Product)
def create_stockinventory(sender, instance, created, **kwargs):
    if created:
        StockInventory.objects.create(product=instance)
    else:
        instance.stockinventory.save()


@receiver(pre_delete, sender=StockEntry)
def update_stock_inventory_stock_entry(sender, instance, using, **kwargs):
    inventory = StockInventory.objects.get(product=instance.purchase_item.product)
    inventory.buy_quantity -= instance.purchase_item.quantity
    inventory.save()
