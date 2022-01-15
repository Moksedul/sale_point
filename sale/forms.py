from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from sale.models import Order


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'buy_rate', 'order_date',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)