from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import formset_factory
from django.shortcuts import render, redirect
from django.views.generic import CreateView

from purchase.forms import PurchaseForm, PurchaseItemForm, SupplierForm


class SupplierCreatePurchase(LoginRequiredMixin, CreateView):
    form_class = SupplierForm
    template_name = 'purchase/supplier_form.html'
    success_url = '/new_purchase'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Add Supplier'
        context['button_name'] = 'Add'
        context['tittle'] = 'Add Supplier | Sale Point'
        return context


@login_required
def purchase_create(request):
    purchase_form = PurchaseForm(request.POST or None)
    purchase_item_set = formset_factory(PurchaseItemForm)
    purchase_item_form_set = purchase_item_set(request.POST or None, request.FILES)
    if request.method == 'POST':
        if purchase_form.is_valid():
            purchase = purchase_form.save(commit=False)
            purchase.added_by = request.user
            purchase.save()
            if purchase_item_form_set.is_valid():
                for form in purchase_item_form_set:
                    order_item = form.save(commit=False)
                    order_item.purchase = purchase
                    order_item.save()
                return redirect('/order_list')
            else:
                purchase_item_form_set = purchase_item_form_set

    else:
        purchase_item_form_set = purchase_item_set

    context = {
        'tittle': 'New Purchase|Sale Point',
        'form_name': 'New Purchase',
        'purchase_form': purchase_form,
        'form_set': purchase_item_form_set,
        'button_name': 'Save',
        'formset_name': 'form',
    }
    return render(request, 'purchase/purchase_form.html', context=context)


@login_required
def order_update(request, pk):
    order = Order.objects.get(id=pk)
    order_form = OrderForm(instance=order)
    customer_form = CustomerForm(instance=Customer.objects.get(id=order.customer.pk))
    order_item_set = inlineformset_factory(
                    Order, OrderItem,
                    fields=('product', 'product_stock', 'quantity', 'price'), extra=0
                    )
    order_item_form_set = order_item_set(instance=order)
    if request.method == 'POST':
        customer_exists = False
        order_form = OrderForm(request.POST or None, instance=order)
        order_item_form_set = order_item_set(request.POST or None, instance=order)
        try:
            customer_phone = request.POST.get('phone_no')
            customer = Customer.objects.get(phone_no=customer_phone)
            customer_form = CustomerForm(request.POST, instance=customer)
            customer_exists = True
        except:
            pass

        if customer_form.is_valid():
            customer = customer_form.save(commit=False)
            if customer_exists:
                customer.save()
            else:
                customer.added_by = request.user
                customer.save()

            if order_form.is_valid():
                order = order_form.save(commit=False)
                order.customer = Customer.objects.get(id=customer.id)
                order.added_by = request.user
                order.save()
                if order_item_form_set.is_valid():
                    for form in order_item_form_set:
                        order_item = form.save(commit=False)
                        order_item.order_no = order
                        order_item.save()
                    return redirect('/order_list')
                else:
                    order_item_form_set = order_item_form_set

    else:
        order_item_form_set = order_item_form_set

    context = {
        'tittle': 'Update Order|Sale Point',
        'form_name': 'Update Order',
        'customer_form': customer_form,
        'order_form': order_form,
        'form_set': order_item_form_set,
        'button_name': 'Update',
        'formset_name': 'orderitem_set',
    }
    return render(request, 'sale/order_form.html', context=context)