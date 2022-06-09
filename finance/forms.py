from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from finance.models import Investment, Expanse


class InvestmentForm(ModelForm):
    class Meta:
        model = Investment
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'added_time', 'updated_time')
        widgets = {
            'date': AdminDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class ExpanseForm(ModelForm):
    class Meta:
        model = Expanse
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'added_time', 'updated_time')
        widgets = {
            'date': AdminDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)