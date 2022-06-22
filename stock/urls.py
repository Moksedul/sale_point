from django.urls import path

from .views import *

urlpatterns = [
    path('stock_list', StockEntryList.as_view(), name='stock-list'),
    path('inventory', Inventories.as_view(), name='inventory'),
    path('product_list', ProductList.as_view(), name='product-list'),
    path('add_product', ProductCreate.as_view(), name='add-product'),
    path('product_attribute_create/<int:product_pk>', product_attribute_create, name='product-attribute-create'),
    path('delete_product/<int:pk>', ProductDelete.as_view(), name='delete-product'),
    path('update_product/<int:pk>', ProductUpdate.as_view(), name='update-product'),
]
