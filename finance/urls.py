from django.urls import path

from .views import *

urlpatterns = [
    path('investment_list', InvestmentList.as_view(), name='investment-list'),
    path('investment_add', InvestmentCreate.as_view(), name='investment-add'),
    path('investment_edit/<int:pk>', InvestmentUpdate.as_view(), name='investment-edit'),
    path('investment_delete/<int:pk>', InvestmentDelete.as_view(), name='investment-delete'),
]
