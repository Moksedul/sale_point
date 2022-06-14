from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm, CheckboxSelectMultiple

from purchase.models import Purchase, PurchaseItem, Supplier


class SupplierForm(ModelForm):
    class Meta:
        model = Supplier
        fields = '__all__'


class PurchaseForm(ModelForm):
    class Meta:
        model = Purchase
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'time_stamp', 'time_updated',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class PurchaseItemForm(ModelForm):
    class Meta:
        model = PurchaseItem
        fields = '__all__'
        exclude = ('purchase', 'inventory_updated')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # if 'product' in self.data:
        #     try:
        #         product = int(self.data.get('product'))
        #         self.fields['product_stock'].queryset = StockEntry.objects.filter(product=product)
        #     except (ValueError, TypeError):
        #         pass
