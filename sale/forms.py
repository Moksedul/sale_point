from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from sale.models import Order, OrderItem


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'time_stamp', 'time_updated')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class OrderItemForm(ModelForm):
    class Meta:
        model = OrderItem
        fields = '__all__'
        exclude = ('order_no',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)