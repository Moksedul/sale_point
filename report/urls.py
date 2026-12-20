from django.urls import path

from .views import *

urlpatterns = [
    
    path('order_report', order_report, name='order-report'),
    path('profit_report', profit_loss_report, name='profit-report'),
    path('dashboard/', insight, name='dashboard'),
    path('insight', insight, name='insight'),
]
