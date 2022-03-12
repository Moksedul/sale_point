from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from setting.models import Product
from stock.models import StockEntry


class StockEntryForm(ModelForm):
    class Meta:
        model = StockEntry
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'sold', 'remaining_qty')
        widgets = {
            'date_added': AdminDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = '__all__'