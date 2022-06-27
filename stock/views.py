from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from purchase.models import PurchaseItem
from sale.models import Order
from setting.models import Product, ProductAttributeValue, AttributeValue
from stock.forms import StockEntryForm, ProductForm
from stock.models import StockEntry, StockInventory
from django.contrib import messages


class StockEntryList(LoginRequiredMixin, ListView):
    model = StockEntry
    template_name = 'stock/stock_entry_list.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        stock_entry_selections = StockEntry.objects.all()
        products = Product.objects.all()

        stock_contains = self.request.GET.get('stock_entry')
        if stock_contains is None:
            stock_contains = 'Select Stock'
        product_contains = self.request.GET.get('product')
        if product_contains is None:
            product_contains = 'Select Product'

        context['products'] = products
        context['stock_selected'] = stock_contains
        context['stock_entry_selections'] = stock_entry_selections
        context['product_selected'] = product_contains
        context['tittle'] = 'Stock Entry List'
        return context

    def get_queryset(self):
        stock_entries = StockEntry.objects.all().order_by('-id')
        stock_contains = self.request.GET.get('stock_entry')
        product_contains = self.request.GET.get('product')

        if product_contains != 'Select Product' and product_contains is not None:
            product = Product.objects.get(product_name=product_contains)
            stock_entries = stock_entries.filter(product=product)

        if stock_contains is not None and stock_contains != 'Select Voucher':
            stock_contains = stock_contains.split('-')[-1]
            stock_entries = stock_entries.filter(id=stock_contains)

        return stock_entries


class StockEntryCreate(LoginRequiredMixin, CreateView):
    form_class = StockEntryForm
    template_name = 'main/general_form.html'

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'New Stock Entry'
        context['button_name'] = 'Save'
        context['tittle'] = 'New Stock Entry | Sale Point'
        return context


class StockEntryUpdate(LoginRequiredMixin, UpdateView):
    model = StockEntry
    form_class = StockEntryForm
    template_name = 'main/general_form.html'

    def form_valid(self, form):
        if not form.instance.added_by:
            form.instance.added_by = self.request.user
        form.instance.updated_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Stock Entry'
        context['button_name'] = 'Update'
        context['tittle'] = 'Update Stock Entry | Sale Point'
        return context


class StockEntryDelete(LoginRequiredMixin, DeleteView):
    model = StockEntry
    template_name = 'main/confirm_delete.html'
    success_url = '/stock_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Stock Entry'
        context['tittle'] = 'Stock Entry Delete'
        context['cancel_url'] = '/stock_list'
        return context


def inventory(request):
    products = Product.objects.all()
    inventories = StockInventory.objects.all()

    context = {
        'objects': inventories,
        'products': products,
    }

    return render(request, 'stock/inventory.html', context)


class Inventories(LoginRequiredMixin, ListView):
    model = StockInventory
    template_name = 'stock/inventory.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        products = Product.objects.all()

        product_contains = self.request.GET.get('product')
        if product_contains is None:
            product_contains = 'Select Product'

        context['products'] = products
        context['product_selected'] = product_contains
        context['tittle'] = 'Product Inventory'
        return context

    def get_queryset(self):
        inventories = StockInventory.objects.all().order_by('-id')
        product_contains = self.request.GET.get('product')

        if product_contains != 'Select Product' and product_contains is not None:
            product = Product.objects.get(product_name=product_contains)
            inventories = inventories.filter(product=product)

        return inventories


class ProductList(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'stock/product_list.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        product_contains = self.request.GET.get('product')
        filter_place_holder = 'type to search'

        context['product_selected'] = product_contains
        context['tittle'] = 'Product List'
        context['filter'] = product_contains
        context['filter_place_holder'] = filter_place_holder
        return context

    def get_queryset(self):
        products = Product.objects.all().order_by('-id')
        product_contains = self.request.GET.get('product')

        if product_contains != '' and product_contains is not None:
            products = products.filter(product_name__contains=product_contains)

        return products


class ProductCreate(LoginRequiredMixin, CreateView):
    form_class = ProductForm
    template_name = 'stock/product_form.html'
    pk = None

    def form_valid(self, form):
        item = form.save()
        self.pk = item.pk
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Add Product'
        context['button_name'] = 'Save'
        context['tittle'] = 'Add Product | Sale Point'
        return context

    def get_success_url(self):
        return reverse("product-attribute-create", kwargs={"product_pk": self.pk})


class ProductUpdate(LoginRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'stock/product_form.html'

    def form_valid(self, form):
        item = form.save()
        self.pk = item.pk
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Product'
        context['button_name'] = 'Next'
        context['tittle'] = 'Update Product | Sale Point'
        return context

    def get_success_url(self):
        return reverse("product-attribute-create", kwargs={"product_pk": self.pk})


class ProductDelete(LoginRequiredMixin, DeleteView):
    model = Product
    template_name = 'main/confirm_delete.html'
    success_url = '/product_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Product'
        context['tittle'] = 'Product Delete'
        context['cancel_url'] = '/product_list'
        return context


def product_attribute(request, product_pk):
    product = Product.objects.get(id=product_pk)
    attributes = product.category.attributes.all()

    if request.POST:
        for attribute in attributes:
            att_value = request.POST.get(attribute.attribute_name)
            try:
                att_value = AttributeValue.objects.get(id=att_value)
                ProductAttributeValue.objects.update_or_create(product=product, attribute_name=attribute,
                                                               defaults={'attribute_value': att_value})
                return redirect(Product)

            except ValueError:
                messages.info(request, 'No Input')
            except IntegrityError as e:
                messages.info(request, e)
    existing_attributes_values = {}
    existing_attributes_ids = {}
    for attribute in product.attributes:
        existing_attributes_values[attribute.attribute_name.attribute_name] = attribute.attribute_value.value
        existing_attributes_ids[attribute.attribute_name.attribute_name] = attribute.attribute_value.id

    context = {
        'product': product,
        'form_name': 'Define Product Specification',
        'attributes': attributes,
        'existing_attributes_values': existing_attributes_values,
        'existing_attributes_ids': existing_attributes_ids,
        'button_name': 'Save',
        'tittle': str(product) + '|Sale Point'
    }
    return render(request, template_name='stock/product_attribute_form.html', context=context)


# for use only when inventory update not gone well through normal process
def inventory_update():
    products = Product.objects.all()

    for product in products:
        inv = StockInventory.objects.get(product=product)
        orders = Order.objects.filter(product=product)
        stock_entries = StockEntry.objects.filter(product=product)

        total_bought_quantity = 0
        for stock_entry in stock_entries:
            total_bought_quantity += stock_entry.quantity

        total_sold_quantity = 0
        for order in orders:
            total_sold_quantity += order.quantity

        balance = total_bought_quantity - total_sold_quantity

        inv.buy_quantity = total_bought_quantity
        inv.sold_quantity = total_sold_quantity
        inv.available_quantity = balance
        inv.save()
        print(str(inv.id) + ' Updated')

    return 0


def stock_entry_create(purchase_item_id, user):
    purchase_item = PurchaseItem.objects.get(id=purchase_item_id)
    msr = (purchase_item.price * .1) + purchase_item.price
    stock_entry = StockEntry(purchase_item=purchase_item, min_sale_rate=msr,
                             remaining_qty=purchase_item.quantity, added_by=user)
    stock_entry.save()
    return stock_entry.pk
