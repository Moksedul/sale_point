from django.urls import path

from purchase.views import purchase_create, SupplierCreatePurchase

urlpatterns = [
    path('add_supplier_purchase', SupplierCreatePurchase.as_view(), name='add-supplier-purchase'),
    path('new_purchase/<int:supplier_pk>', purchase_create, name='new-purchase'),
]
