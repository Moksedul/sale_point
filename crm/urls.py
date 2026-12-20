from django.urls import path

from .views import CustomerList

urlpatterns = [
    path('customer_list', CustomerList.as_view(), name='customer-list'),
]
