from django.db.models.signals import post_save
from django.dispatch import receiver

from setting.models import Product
from .models import StockInventory

# for signal function execution please add below function under AppConfig class in app.py
# def ready(self):
#         import user.signals


@receiver(post_save, sender=Product)
def create_stockinventory(sender, instance, created, **kwargs):
    if created:
        StockInventory.objects.create(product=instance)
    else:
        instance.stockinventory.save()

