from django.urls import path

from purchase.views import purchase_create, SupplierCreatePurchase, PurchaseList, purchase_update, synch_to_stock, \
    PurchaseDelete, purchase_item_stock_updated

urlpatterns = [
    path('add_supplier_purchase', SupplierCreatePurchase.as_view(), name='add-supplier-purchase'),
    path('new_purchase/<int:supplier_pk>', purchase_create, name='new-purchase'),
    path('purchase_list', PurchaseList.as_view(), name='purchase-list'),
    path('purchase_edit/<int:pk>', purchase_update, name='purchase-edit'),
    path('synch_stock_entry/<int:purchase_id>', synch_to_stock, name='synch-stock-entry'),
    path('purchase_delete/<int:pk>', PurchaseDelete.as_view(), name='purchase-delete'),
    path('is_inventory_completed', purchase_item_stock_updated, name='is-inventory-completed')
]
