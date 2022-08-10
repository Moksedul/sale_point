# forms

class PurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseItem
        fields = ['grade', 'quantity', 'weight']

    def __init__(self, *arg, **kwarg):
        super().__init__(*arg, **kwarg)
        self.empty_permitted = False


PurchaseFormSet = inlineformset_factory(
    Purchase, PurchaseItem, form=PurchaseItemForm,
    fields=['grade', 'quantity', 'weight', ], extra=1
)


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ('batch', 'product', 'manufacturer', 'mfg_date', 'expiry_date', 'clearing_cost', 'total_cost')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for fieldname in self.fields:
            self.fields[fieldname].help_text = None

        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('product', css_class='form-group col-md-12 mb-0'),
            ),
            Row(
                Column('batch', css_class='form-group col-md-6 mb-0'),
                Column('manufacturer', css_class='form-group col-md-6 mb-0'),
            ),
            Row(
                Column('mfg_date', css_class='form-group col-md-6 mb-0'),
                Column('expiry_date', css_class='form-group col-md-6 mb-0'),
            ),
            Row(
                Column('clearing_cost', css_class='form-group col-md-6 mb-0'),
                Column('total_cost', css_class='form-group col-md-6 mb-0'),
            ),
            Div(
                Row(
                    Column(
                        Fieldset('Purchase Item', Formset('formset'))
                    )
                ),
                css_class='col'
            ),
            Row(
                Column(
                    Submit('submit', 'Save')
                ),
            )
        )


# views
class PurchaseCreateView(CreateView):
    model = Purchase
    form_class = PurchaseForm
    template_name = 'add.html'
    success_url = reverse_lazy('purchase_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = PurchaseFormSet(self.request.POST)
        else:
            context['formset'] = PurchaseFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        with transaction.atomic():
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
                return super().form_valid(form)
            else:
                return self.render_to_response(context)