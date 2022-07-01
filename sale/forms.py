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


class OrderFormAfterConfirmed(ModelForm):
    class Meta:
        model = Order
        fields = ('delivered', 'returned', 'return_reason', 'canceled', 'cancel_reason', 'comments', )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class OrderItemForm(ModelForm):
    class Meta:
        model = OrderItem
        fields = '__all__'
        exclude = ('order_no', 'inventory_updated')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # if 'product' in self.data:
        #     try:
        #         product = int(self.data.get('product'))
        #         self.fields['product_stock'].queryset = StockEntry.objects.filter(product=product)
        #     except (ValueError, TypeError):
        #         pass


class OrderItemForm2(ModelForm):
    class Meta:
        model = OrderItem
        fields = '__all__'
        exclude = ('order_no', 'inventory_updated')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].id = 'Okay'
