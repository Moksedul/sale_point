from django.urls import path

from .views import *

urlpatterns = [
    
    path('order_report',order_report, name='order-report'),
]