import csv

from django.http import HttpResponse
from django.shortcuts import render

from sale.models import Order


def order_report(request):
    date_from = request.POST.get('date_from')
    date_to = request.POST.get('date_to')
    formate = request.POST.get('formate')
    orders = Order.objects.filter(order_date__range=[date_from, date_to])

    context = {
        'tittle': 'Order Report',
        'button_name': 'Export'
    }
    return render(request, 'report/order_report.html', context)

