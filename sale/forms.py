from django import forms
from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from sale.models import Order, OrderItem, OrderPayment, OrderRefund
from stock.models import StockEntry


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'time_stamp', 'time_updated', 'confirmed', 'canceled')

        widgets = {
            'order_date': AdminDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class OrderFormAfterConfirmed(ModelForm):
    class Meta:
        model = Order
        fields = ('delivered', 'returned', 'return_reason', 'canceled', 'cancel_reason', 'comments', 'delivery_vendor',
                  'delivery_id', 'delivery_charge_paid')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class OrderItemForm(ModelForm):
    class Meta:
        model = OrderItem
        fields = '__all__'
        exclude = ('order_no', 'inventory_updated')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.empty_permitted = False
        self.fields['product_stock'].queryset = StockEntry.objects.exclude(remaining_qty=0)
        self.fields['product'].widget.attrs['onchange'] = '$selectStock(this)'

        # if 'product' in self.data:
        #     try:
        #         product = int(self.data.get('product'))
        #         self.fields['product_stock'].queryset = StockEntry.objects.filter(product=product)
        #     except (ValueError, TypeError):
        #         pass


class OrderPaymentForm(ModelForm):
    class Meta:
        model = OrderPayment
        fields = '__all__'
        exclude = ('order',)

        labels = {
            'payment_method': 'Mode',
            'paid_amount': 'Amount'
        }

    def __init__(self, *arg, **kwarg):
        super().__init__(*arg, **kwarg)
        # self.empty_permitted = False


class OrderRefundForm(ModelForm):
    class Meta:
        model = OrderRefund
        fields = '__all__'
        exclude = ('order', 'refund_date')

        labels = {
            'refund_method': 'Mode',
            'refund_amount': 'Amount'
        }

    def __init__(self, *arg, **kwarg):
        super().__init__(*arg, **kwarg)
        # self.empty_permitted = False