from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm, CheckboxSelectMultiple

from sale.models import Order, OrderItem
from stock.models import StockEntry


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'time_stamp', 'time_updated', 'confirmed', 'canceled')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class OrderItemForm(ModelForm):
    class Meta:
        model = OrderItem
        fields = '__all__'
        exclude = ('order_no',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields["product_serial"].widget = CheckboxSelectMultiple()
        # self.fields["product_serial"].queryset = StockEntry.objects.all()