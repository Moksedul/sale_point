from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import formset_factory
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.generic import CreateView, ListView

from purchase.forms import PurchaseForm, PurchaseItemForm, SupplierForm
from purchase.models import Purchase, PurchaseItem, Supplier
from setting.models import Product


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
        context['tittle'] = 'Order List'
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