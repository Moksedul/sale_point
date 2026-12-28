from itertools import chain

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import formset_factory, inlineformset_factory, Textarea
from django.forms.widgets import Input
from django.shortcuts import get_object_or_404, render, redirect
from django.views.generic import ListView, UpdateView, CreateView, DeleteView

from crm.forms import CustomerForm
from crm.models import Customer
from purchase.models import PurchaseItem
from sale.forms import OrderForm, OrderItemForm, OrderFormAfterConfirmed, OrderPaymentForm, OrderRefundForm
from sale.models import Order, OrderItem, OrderPayment, OrderRefund
from setting.models import Product, Business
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
        if not product_contains:
            product_contains = 'Select Product'
        else:
            product_contains = Product.objects.get(id=product_contains)

        context['products'] = products
        context['product_selected'] = product_contains
        context['tittle'] = 'Order List'
        context['filter'] = filter_value
        context['filter_place_holder'] = filter_place_holder
        return context

    def get_queryset(self):
        orders = Order.visible_to(self.request.user).order_by('confirmed', '-id')

        product_contains = self.request.GET.get('product')

        if product_contains != 'Select Product' and product_contains:
            product = Product.objects.get(id=product_contains)
            order_item = OrderItem.objects.filter(product=product)
            order_id = []
            for item in order_item:
                order_id.append(item.order_no.id)
            orders = orders.filter(id__in=order_id)

        filter_val = self.request.GET.get('filter')
        if filter_val != '' and filter_val:
            customers_by_name = Customer.objects.filter(name__contains=filter_val)
            customers_by_phone = Customer.objects.filter(phone_no__contains=filter_val)
            customers_by_email = Customer.objects.filter(email__contains=filter_val)
            customers_by_address = Customer.objects.filter(address__contains=filter_val)
            filtered_customers = list(chain(customers_by_name, customers_by_phone, customers_by_email,
                                            customers_by_address))

            orders = orders.filter(customer__in=filtered_customers)
            # orders_by_name = orders.filter(customer__in=customer)
            # if not orders_by_name.exists():
            #     customer = Customer.objects.filter(phone_no__contains=filter_val)
            #     orders_by_phone = orders.filter(customer__in=customer)
            #     if orders_by_phone.exists():
            #         orders = orders_by_phone
            #     elif not orders_by_phone.exists():
            #         customer = Customer.objects.filter(email=filter_val)
            #         orders = orders.filter(customer__in=customer)
            # else:
            #     orders = orders_by_name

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
    template_name = 'sale/order_form_after_confirmed.html'

    def get_form_class(self):
        return OrderFormAfterConfirmed

    def form_valid(self, form):
        if not form.instance.added_by:
            form.instance.added_by = self.request.user
        form.instance.updated_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Order'
        context['button_name'] = 'Update'
        context['tittle'] = 'Update Order | Sale Point'
        return context


def writable_orders(user, permission):
    orders = Order.visible_to(user)
    if user.is_staff or user.has_perm(permission):
        return orders
    return orders.filter(added_by=user)


class OrderDelete(LoginRequiredMixin, DeleteView):
    model = Order
    template_name = 'main/confirm_delete.html'
    success_url = '/order_list'

    def get_queryset(self):
        return writable_orders(self.request.user, 'sale.delete_order')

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

    order_item_set = formset_factory(OrderItemForm, extra=0)
    order_item_form_set = order_item_set(request.POST or None, request.FILES, prefix='order_item')

    order_payment_set = formset_factory(OrderPaymentForm)
    order_payment_form_set = order_payment_set(request.POST or None, request.FILES, prefix='order_payment')

    if request.method == 'POST':
        customer_exists = False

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
                    if order_payment_form_set.is_valid():
                        for form in order_payment_form_set:
                            order_payment = form.save(commit=False)
                            order_payment.order = order
                            order_payment.save()
                    return redirect('/order_list')
                else:
                    order_item_form_set = order_item_set(prefix='order_item')
                    order_payment_form_set = order_payment_set(prefix='order_payment')

    else:
        order_item_form_set = order_item_set(prefix='order_item')
        order_payment_form_set = order_payment_set(prefix='order_payment')

    context = {
        'tittle': 'New Order|Sale Point',
        'form_name': 'New Order',
        'customer_form': customer_form,
        'order_form': order_form,
        'order_item_form_set': order_item_form_set,
        'order_payment_form_set': order_payment_form_set,
        'button_name': 'Save',
        'formset_order_item': 'order_item',
        'form_widget': True,  # for date selection widget
    }
    return render(request, 'sale/order_form.html', context=context)


@login_required
def order_update(request, pk):
    order = get_object_or_404(writable_orders(request.user, 'sale.change_order'), pk=pk)
    order_form = OrderForm(instance=order)
    customer_form = CustomerForm(instance=Customer.objects.get(id=order.customer.pk))
    order_item_set = inlineformset_factory(Order, OrderItem, form=OrderItemForm, extra=0, can_delete=True)
    order_item_form_set = order_item_set(instance=order, prefix='order_item')

    order_payment_set = inlineformset_factory(Order, OrderPayment, form=OrderPaymentForm, extra=1, can_delete=True)
    order_payment_form_set = order_payment_set(instance=order, prefix='order_payment')

    if request.method == 'POST':
        customer_exists = False
        order_form = OrderForm(request.POST or None, instance=order)
        order_item_form_set = order_item_set(request.POST or None, instance=order, prefix='order_item')
        order_payment_form_set = order_payment_set(request.POST or None, instance=order, prefix='order_payment')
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
                if order.added_by:
                    pass
                else:
                    order.added_by = request.user
                order.save()
                if order_item_form_set.is_valid():
                    for form in order_item_form_set:
                        order_item = form.save(commit=False)
                        order_item.order_no = order
                        # order_item.save() # item does not delete if it save here
                    order_item_form_set.save()
                    if order_payment_form_set.is_valid():
                        for form in order_payment_form_set:
                            order_payment = form.save(commit=False)
                            order_payment.order = order
                        order_payment_form_set.save()
                    return redirect('/order_list')
                else:
                    order_item_form_set = order_item_form_set
                    order_payment_form_set = order_payment_form_set
    else:
        order_item_form_set = order_item_form_set
        order_payment_form_set = order_payment_form_set
    context = {
        'order': order,
        'tittle': 'Update Order|Sale Point',
        'form_name': 'Update Order',
        'customer_form': customer_form,
        'order_form': order_form,
        'order_item_form_set': order_item_form_set,
        'order_payment_form_set': order_payment_form_set,
        'button_name': 'Update',
        'formset_order_item': 'order_item',
        'form_widget': True,  # for date selection widget
    }
    return render(request, 'sale/order_form.html', context=context)


@login_required
def order_update_after_confirmed(request, pk):
    order = get_object_or_404(writable_orders(request.user, 'sale.change_order'), pk=pk)
    order_form = OrderFormAfterConfirmed(instance=order)

    order_payment_set = inlineformset_factory(Order, OrderPayment, form=OrderPaymentForm, extra=1, can_delete=True)
    order_payment_form_set = order_payment_set(instance=order, prefix='order_payment')

    order_refund_set = inlineformset_factory(
        Order, OrderRefund, form=OrderRefundForm, extra=1, can_delete=True,
    )

    order_refund_form_set = order_refund_set(instance=order)

    if request.method == 'POST':
        order_form = OrderFormAfterConfirmed(request.POST or None, instance=order)
        order_refund_form_set = order_refund_set(request.POST or None, instance=order)
        order_payment_form_set = order_payment_set(request.POST or None, instance=order, prefix='order_payment')

        if order_form.is_valid():
            order = order_form.save(commit=False)
            if not order.added_by:
                order.added_by = request.user
            order.updated_by = request.user
            order.save()
            if order_refund_form_set.is_valid():
                print('refund')
                for form in order_refund_form_set:
                    order_refund = form.save(commit=False)
                    order_refund.order_no = order
                order_refund_form_set.save()
            else:
                order_refund_form_set = order_refund_form_set
                order_payment_form_set = order_payment_form_set

            if order_payment_form_set.is_valid():
                print('payment')
                for form in order_payment_form_set:
                    order_payment = form.save(commit=False)
                    order_payment.order = order
                order_payment_form_set.save()
                return redirect('/order_list')
            else:
                order_refund_form_set = order_refund_form_set
                order_payment_form_set = order_payment_form_set
    else:
        order_refund_form_set = order_refund_form_set
        order_payment_form_set = order_payment_form_set
    context = {
        'order': order,
        'tittle': 'Update Order|Sale Point',
        'form_name': 'Update Order',
        'order_form': order_form,
        'order_refund_form_set': order_refund_form_set,
        'order_payment_form_set': order_payment_form_set,
        'button_name': 'Update',
        'form_widget': True,  # for date selection widget
    }
    return render(request, 'sale/order_form_after_confirmed.html', context=context)


@login_required
def order_confirm(request, pk):
    confirmed = request.GET.get('confirmed')
    order = get_object_or_404(writable_orders(request.user, 'sale.change_order'), pk=pk)
    if confirmed:
        order.confirmed = True
        order.save()
        messages.success(request, 'Order ' + order.order_no + ' Has Been Confirmed!')
        return redirect(Order)

    context = {
        'order': order,
    }
    return render(request, 'sale/confirm_order.html', context=context)


@login_required
def invoice(request, pk):
    business = Business.objects.all().last()
    orders = Order.visible_to(request.user).filter(id=pk)

    context = {
        'title': 'Invoice Print',
        'business': business,
        'orders': orders,


    }
    return render(request, 'sale/invoice.html', context=context)


@login_required
def mass_invoice_print(request):
    orders_selected = request.POST.getlist('selected_orders')
    business = Business.objects.all().last()
    orders = Order.visible_to(request.user).filter(id__in=orders_selected)

    context = {
        'title': 'Invoice Print',
        'business': business,
        'orders': orders,


    }
    return render(request, 'sale/invoice.html', context=context)
