from django.contrib import admin
from import_export.admin import ImportExportModelAdmin


from sale.models import Order


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    list_display = (
        "customer_name", "phone_no", "product",
        "quantity", "price", "buy_rate", 'delivery_charge', 'total_amount', 'profit',
        'order_date', 'added_by',
                    )
