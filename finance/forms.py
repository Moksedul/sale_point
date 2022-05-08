from django.contrib.admin.widgets import AdminDateWidget
from django.forms import ModelForm

from finance.models import Investment


class InvestmentForm(ModelForm):
    class Meta:
        model = Investment
        fields = '__all__'
        exclude = ('added_by', 'updated_by', 'added_time', 'updated_time')
        widgets = {
            'date_added': AdminDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
