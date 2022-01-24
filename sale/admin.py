from django.contrib import admin
from import_export.admin import ImportExportModelAdmin


from sale.models import Order


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    list_display = (
        "customer_name", "phone_no", 'address', "product",
        "quantity", "price", 'delivery_charge', 'total_amount',  'buy_rate', 'profit',
        'order_date', 'added_by', 'time_updated'
                    )
