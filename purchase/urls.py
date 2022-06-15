from django.urls import path

from purchase.views import purchase_create, SupplierCreatePurchase, PurchaseList, purchase_update

urlpatterns = [
    path('add_supplier_purchase', SupplierCreatePurchase.as_view(), name='add-supplier-purchase'),
    path('new_purchase/<int:supplier_pk>', purchase_create, name='new-purchase'),
    path('purchase_list', PurchaseList.as_view(), name='purchase-list'),
    path('purchase_edit/<int:pk>', purchase_update, name='purchase-edit')
]
