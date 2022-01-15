from django.urls import path

from .views import *

urlpatterns = [
    path('order_list', OrderList.as_view(), name='order-list'),
    path('new_order', OrderCreate.as_view(), name='new-order'),
    path('update_order/<int:pk>', OrderUpdate.as_view(), name='update-order'),
    path('delete_order/<int:pk>', OrderDelete.as_view(), name='delete-order'),
    path('load_order_pre_info/', load_pre_order_info, name='load-order-pre-info'),
    path('load_order_total_amount/', load_order_total_amount, name='load-order-total-amount'),
]
