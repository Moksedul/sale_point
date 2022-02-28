from django.forms import ModelForm

from crm.models import Customer


class CustomerForm(ModelForm):
    class Meta:
        model = Customer
        fields = '__all__'
        exclude = ('order_no',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)