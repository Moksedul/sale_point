from django.contrib import admin
from import_export.admin import ImportExportModelAdmin


from sale.models import Order, OrderItem


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    list_display = ("customer",)


admin.site.register(OrderItem)
