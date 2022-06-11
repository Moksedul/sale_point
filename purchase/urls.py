from django.urls import path

from purchase.views import purchase_create

urlpatterns = [
    path('new_purchase', purchase_create, name='new-purchase'),
]
