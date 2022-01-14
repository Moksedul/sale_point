from django.urls import path

from .views import *

urlpatterns = [
    path('stock_list', StockEntryList.as_view(), name='stock-list'),
    path('new_stock_entry', StockEntryCreate.as_view(), name='new-stock-entry'),
    path('update_stock_entry/<int:pk>', StockEntryUpdate.as_view(), name='update-stock-entry'),
    path('delete_stock_entry/<int:pk>', StockEntryDelete.as_view(), name='delete-stock-entry'),
    path('inventory', Inventories.as_view(), name='inventory'),
    path('product_list', ProductList.as_view(), name='product-list'),
    path('add_product', ProductCreate.as_view(), name='add-product'),
    path('delete_product/<int:pk>', ProductDelete.as_view(), name='delete-product'),
    path('update_product/<int:pk>', ProductUpdate.as_view(), name='update-product'),
]
