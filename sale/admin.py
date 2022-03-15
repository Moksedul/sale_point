from django.contrib import admin
from import_export.admin import ImportExportModelAdmin


from sale.models import Order, OrderItem


class OrderItemAdmin(admin.ModelAdmin):

    def get_actions(self, request):
        actions = super().get_actions(request)
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    list_display = ("customer",)


# admin.site.register(OrderItem, OrderItemAdmin)
