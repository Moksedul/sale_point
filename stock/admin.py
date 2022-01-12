from django.contrib import admin

from stock.models import StockEntry, StockInventory

admin.site.register(StockEntry)
admin.site.register(StockInventory)
