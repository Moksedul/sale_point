from django.urls import path

from purchase.views import purchase_create, SupplierCreate

urlpatterns = [
    path('add_supplier', SupplierCreate.as_view(), name='add-supplier'),
    path('new_purchase', purchase_create, name='new-purchase'),
]
