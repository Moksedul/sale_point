from django.urls import path

from purchase.views import purchase_create, SupplierCreatePurchase

urlpatterns = [
    path('add_supplier', SupplierCreatePurchase.as_view(), name='add-supplier'),
    path('new_purchase', purchase_create, name='new-purchase'),
]
