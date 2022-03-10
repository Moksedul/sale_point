from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import formset_factory
from django.shortcuts import render, redirect
from django.views.generic import ListView, UpdateView, CreateView, DeleteView

from crm.forms import CustomerForm
from sale.forms import OrderForm, OrderItemForm
from sale.models import Order
from setting.models import Product
from stock.models import StockInventory, StockEntry


class OrderList(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'sale/order_list.html'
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
        staff = self.request.user.is_staff
        if staff:
            orders = Order.objects.all().order_by('-id')
        else:
            orders = Order.objects.filter(added_by=self.request.user)

        product_contains = self.request.GET.get('product')

        if product_contains != 'Select Product' and product_contains is not None:
            product = Product.objects.get(product_name=product_contains)
            orders = orders.filter(product=product)

        filter_val = self.request.GET.get('filter')
        if filter_val != '' and filter_val:
            orders_by_name = orders.filter(customer_name__contains=filter_val)
            if not orders_by_name.exists():
                orders_by_phone = orders.filter(phone_no__contains=filter_val)
                if orders_by_phone.exists():
                    orders = orders_by_phone
                elif not orders_by_phone.exists():
                    orders = orders.filter(email__contains=filter_val)
            else:
                orders = orders_by_name

        return orders


class OrderCreate(LoginRequiredMixin, CreateView):
    form_class = OrderForm
    template_name = 'sale/order_form.html'

    def form_valid(self, form):
        stock_entry = StockEntry.objects.filter(product=form.instance.product).last()
        form.instance.buy_rate = stock_entry.buying_rate
        form.instance.added_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'New Order'
        context['button_name'] = 'Save'
        context['tittle'] = 'New Order | Sale Point'
        return context


class OrderUpdate(LoginRequiredMixin, UpdateView):
    model = Order
    form_class = OrderForm
    template_name = 'sale/order_form.html'

    def form_valid(self, form):
        if not form.instance.added_by:
            form.instance.added_by = self.request.user
        form.instance.updated_by = self.request.user
        stock_entry = StockEntry.objects.filter(product=form.instance.product).last()
        form.instance.buy_rate = stock_entry.buying_rate
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Order'
        context['button_name'] = 'Update'
        context['tittle'] = 'Update Order | Sale Point'
        return context


class OrderDelete(LoginRequiredMixin, DeleteView):
    model = Order
    template_name = 'main/confirm_delete.html'
    success_url = '/order_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Order'
        context['tittle'] = 'Order Delete'
        context['cancel_url'] = '/order_list'
        return context


def load_pre_order_info(request):
    product_id = request.GET.get('product')

    try:
        stock_entry = StockEntry.objects.filter(product_id=product_id).last()
    except:
        stock_entry = None

    try:
        inventory = StockInventory.objects.get(product_id=product_id)
    except:
        inventory = None

    context = {
        'stock_entry': stock_entry,
        'inventory': inventory,
    }
    return render(request, 'sale/order_pre_info.html', context)


def load_order_total_amount(request):
    product_id = request.GET.get('product')

    rate = request.GET.get('rate')
    quantity = request.GET.get('quantity')
    delivery_charge = request.GET.get('delivery_charge')
    discount = request.GET.get('discount')
    print(discount)
    if rate and quantity:
        total_amount = float(rate) * float(quantity)
    else:
        total_amount = 0

    if delivery_charge:
        total_amount += float(delivery_charge)
    if discount:
        total_amount -= float(discount)

    context = {
        'total_amount': total_amount,
    }

    return render(request, 'sale/order_total_amount.html', context)


@login_required
def order_create(request):
    customer_form = CustomerForm(request.POST or None)
    order_form = OrderForm(request.POST or None)
    order_item_set = formset_factory(OrderItemForm)
    order_item_form_set = order_item_set(request.POST or None, request.FILES)
    print(customer_form.cleaned_data['phone_no'])
    if request.method == 'POST':

        customer_is_valid = False
        if customer_form.is_valid():
            print('Customer ok')
            if order_form.is_valid():
                print('Order OK')
                # order = order_form.save(commit=False)
                # order.added_by = request.user
                if order_item_form_set.is_valid():
                    # order_item_form_set.save()
                    for form in order_item_form_set:
                        print('order item')
                    # return redirect('/order_list')
                else:
                    order_item_form_set = order_item_form_set
                    print(print(order_item_form_set))

    else:
        order_item_form_set = order_item_set

    context = {
        'tittle': 'New Order|Sale Point',
        'form_name': 'New Order',
        'customer_form': customer_form,
        'order_form': order_form,
        'form_set': order_item_form_set,
        'button_name': 'Save',
        'formset_name': 'order_set',
    }
    return render(request, 'sale/order_form.html', context=context)
