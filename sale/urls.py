from django.urls import path

from core.utils import autocomplete_search_customer, select_customer, load_stock_options, load_products_with_barcode, \
    order_item_data
from .views import *

urlpatterns = [
    path('order_list', OrderList.as_view(), name='order-list'),
    path('new_order', order_create, name='new-order'),
    path('new_order_item', load_products_with_barcode, name='new-order-item'),
    path('order_item_price', order_item_data, name='order-item-price'),
    path('stock_options/', load_stock_options, name='stock-options'),
    path('update_order/<int:pk>', order_update, name='update-order'),
    path('update_order_after_confirmed/<int:pk>', order_update_after_confirmed, name='update-order-after-confirmed'),
    path('confirm_order/<int:pk>', order_confirm, name='confirm-order'),
    path('delete_order/<int:pk>', OrderDelete.as_view(), name='delete-order'),
    path('load_order_pre_info/', load_pre_order_info, name='load-order-pre-info'),
    path('load_order_total_amount/', load_order_total_amount, name='load-order-total-amount'),
    path('autocomplete_search_customer', autocomplete_search_customer, name='autocomplete-search-customer'),
    path('select_customer', select_customer, name='select-customer'),
    path('invoice/<int:pk>', invoice, name='invoice'),
    path('mass_invoice_print', mass_invoice_print, name='mass-invoice-print')
]
