from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from import_export.fields import Field

from sale.models import Order, OrderItem


class OrderItemAdmin(admin.ModelAdmin):

    def get_actions(self, request):
        actions = super().get_actions(request)
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions


class OrderResource(resources.ModelResource):

    order_no = Field()

    class Meta:
        model = Order
        fields = ('id',)

    def dehydrate_order_no(self, order):
        order_no = getattr(order.order_no, "name", "unknown")

        return order_no


@admin.register(Order)
class OrderAdmin(ImportExportModelAdmin):
    resource_class = OrderResource
    list_display = ("customer",)


# admin.site.register(OrderItem, OrderItemAdmin)



