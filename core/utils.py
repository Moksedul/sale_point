from itertools import chain

from django.contrib.auth.decorators import login_required
from django.core.exceptions import BadRequest
from django.http import JsonResponse
from django.shortcuts import render
from django.views.defaults import bad_request

from crm.models import Customer
from purchase.models import PurchaseItem
from sale.models import Order
from setting.models import Product
from stock.models import StockEntry


@login_required
def autocomplete_search_customer(request):
    customers = Customer.visible_to(request.user)
    data = []

    if 'term' in request.GET:
        term = request.GET.get('term')
        qs1 = customers.filter(name__contains=term)
        qs2 = customers.filter(phone_no__contains=term)
        qs3 = customers.filter(address__contains=term)
        qs4 = customers.filter(email__contains=term)
        data1 = [item.name for item in qs1]
        data2 = [item.phone_no for item in qs2]
        data3 = [item.address for item in qs3]
        data4 = [item.email for item in qs4]
        data = list(chain(data1, data2, data3, data4))
    return JsonResponse(data, safe=False)


@login_required
def select_customer(request):
    phone_no = request.GET.get('phone_no')
    customer = Customer.visible_to(request.user).filter(phone_no=phone_no).first() if phone_no else None
    if customer:
        data = {
            'customer_name': customer.name,
            'customer_email': customer.email,
            'customer_address': customer.address,
        }
    else:
        data = {}
    return JsonResponse(data=data, safe=False)


def load_stock_options(request):
    product_id = request.GET.get('product_id')
    options = []
    if product_id:
        purchase_items = PurchaseItem.objects.filter(product=product_id)
        stock_entries = StockEntry.objects.filter(purchase_item__in=purchase_items).order_by('id')
        options = [stock for stock in stock_entries if stock.real_time_quantity > 0]

    context = {
        'options': options,
    }
    return render(request, 'sale/dropdown_options.html', context)


def order_item_data(request):
    product_id = request.GET.get('product_id')
    purchase_item = PurchaseItem.objects.filter(product=product_id)
    stock = StockEntry.objects.filter(purchase_item__in=purchase_item).last()

    data = {
        'price': stock.max_sale_rate,
    }
    return JsonResponse(data=data, safe=False)


def load_products_with_barcode(request):
    barcode = request.GET.get('barcode')
    product = Product.objects.filter(barcode=barcode)
    purchase_item = PurchaseItem.objects.filter(product__in=product)
    stocks = StockEntry.objects.filter(purchase_item__in=purchase_item).order_by('id')
    context = {
        'options': product,
    }
    if stocks:
        return render(request, 'sale/dropdown_options.html', context)
    else:
        raise BadRequest('Invalid request.')


def autocomplete_search_products(request):

    # products = Product.objects.filter(product_name=request.user)
    data = []

    if 'term' in request.GET:
        term = request.GET.get('term')
        qs1 = Product.objects.filter(product_name__contains=term)
        data = [item.product_name for item in qs1]
        # data = list(chain(data1, data2))
    return JsonResponse(data, safe=False)
