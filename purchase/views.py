from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import formset_factory, inlineformset_factory
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.generic import CreateView, ListView, DeleteView

from purchase.forms import PurchaseForm, PurchaseItemForm, SupplierForm
from purchase.models import Purchase, PurchaseItem, Supplier
from setting.models import Product
from stock.models import StockEntry
from stock.views import stock_entry_create


class SupplierCreatePurchase(LoginRequiredMixin, CreateView):
    form_class = SupplierForm
    template_name = 'main/general_form.html'
    pk = None

    def form_valid(self, form):
        item = form.save()
        self.pk = item.pk
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Add Supplier'
        context['button_name'] = 'Add'
        context['tittle'] = 'Add Supplier | Sale Point'
        return context

    def get_success_url(self):
        return reverse("new-purchase", kwargs={"supplier_pk": self.pk})


@login_required
def purchase_create(request, supplier_pk):

    purchase_form = PurchaseForm(request.POST or None, initial={'supplier': supplier_pk})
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
                return redirect('/purchase_list')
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


class PurchaseList(LoginRequiredMixin, ListView):
    model = Purchase
    template_name = 'purchase/purchase_list.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        products = Product.objects.all()
        filter_value = self.request.GET.get('filter')
        filter_place_holder = 'type to search'

        product_contains = self.request.GET.get('product')
        if product_contains is None:
            product_contains = 'Select Product'

        context['products'] = products
        context['product_selected'] = product_contains
        context['tittle'] = 'Purchase List'
        context['filter'] = filter_value
        context['filter_place_holder'] = filter_place_holder
        return context

    def get_queryset(self):

        purchases = Purchase.objects.all().order_by('-id')

        product_contains = self.request.GET.get('product')

        if product_contains != 'Select Product' and product_contains is not None:
            product = Product.objects.get(product_name=product_contains)
            purchase_item = PurchaseItem.objects.filter(product=product)
            purchase_id = []
            for item in purchase_item:
                purchase_id.append(item.order_no.id)
            purchases = purchases.filter(id__in=purchase_id)

        filter_val = self.request.GET.get('filter')
        if filter_val != '' and filter_val:
            supplier = Supplier.objects.filter(supplier_name=filter_val)
            purchases_by_name = purchases.filter(supplier__in=supplier)
            if not purchases_by_name.exists():
                supplier = Supplier.objects.filter(supplier_phone=filter_val)
                purchases_by_phone = purchases.filter(supplier__in=supplier)
                if purchases_by_phone.exists():
                    purchases = purchases_by_phone
                elif not purchases_by_phone.exists():
                    supplier = Supplier.objects.filter(supplier_email=filter_val)
                    purchases = purchases.filter(customer__in=supplier)
            else:
                purchases = purchases_by_name

        return purchases


@login_required
def purchase_update(request, pk):
    purchase = Purchase.objects.get(id=pk)
    purchase_form = PurchaseForm(instance=purchase)
    purchase_item_set = inlineformset_factory(
                    Purchase, PurchaseItem,
                    fields=('product', 'quantity', 'price'), extra=0
                    )
    purchase_item_form_set = purchase_item_set(instance=purchase)
    if request.method == 'POST':
        purchase_form = PurchaseForm(request.POST or None, instance=purchase)
        purchase_item_form_set = purchase_item_set(request.POST or None, instance=purchase)

        if purchase_form.is_valid():
            purchase = purchase_form.save(commit=False)
            purchase.added_by = request.user
            purchase.save()
            if purchase_item_form_set.is_valid():
                for form in purchase_item_form_set:
                    purchase_item = form.save(commit=False)
                    purchase_item.order_no = purchase
                    # purchase_item.save() # item does not delete if it save here
                    purchase_item_form_set.save()
                return redirect('/purchase_list')
            else:
                purchase_item_form_set = purchase_item_form_set

    else:
        purchase_item_form_set = purchase_item_form_set

    context = {
        'tittle': 'Update Purchase|Sale Point',
        'form_name': 'Update Purchase',
        'purchase_form': purchase_form,
        'form_set': purchase_item_form_set,
        'button_name': 'Update',
        'formset_name': 'purchaseitem_set',
    }
    return render(request, 'purchase/purchase_form.html', context=context)


class PurchaseDelete(LoginRequiredMixin, DeleteView):
    model = Purchase
    template_name = 'main/confirm_delete.html'
    success_url = '/purchase_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Purchase'
        context['tittle'] = 'Purchase Delete'
        context['cancel_url'] = '/purchase_list'
        return context


def synch_to_stock(request, purchase_id):
    purchase_items = PurchaseItem.objects.filter(purchase=purchase_id)
    user = request.user
    for item in purchase_items:
        if not item.inventory_updated:
            stock_entry_create(item.id, user)
            item.inventory_updated = True
            item.save()
        else:
            pass
    messages.success(request, 'Stock is Updated!')
    return redirect(StockEntry)


def purchase_item_stock_updated(request):
    purchase_item_id = request.GET.get('purchase_item')
    inventory_updated = False
    if purchase_item_id:
        purchase_item = PurchaseItem.objects.get(id=purchase_item_id)
        inventory_updated = purchase_item.inventory_updated
    else:
        inventory_updated = False
    return JsonResponse({"inventory_updated": inventory_updated})