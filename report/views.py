import csv

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.timezone import now

from sale.models import Order
from stock.views import inventory_update


def order_report(request):
    # inventory_update()
    date_from = request.POST.get('date_from')
    date_to = request.POST.get('date_to')
    formate = request.POST.get('formate')
    orders = Order.objects.filter(order_date__range=[date_from, date_to])
    if formate == 'csv':
        response = HttpResponse(
            content_type='text/csv',
            headers={'Content-Disposition': 'attachment; filename='+"from_"+str(date_from)+"_to_"+str(date_to)+'.csv'},
        )
        writer = csv.writer(response)
        writer.writerow(["Customer Name", "Phone No", 'Address', "Product",
                         "Quantity", "Price",
                         'Deliver Charge', 'Total Amount', "Buy Rate", 'Profit',
                         'Order Date', 'Added By', 'Updated By'])
        total_quantity = 0
        grand_total_amount = 0
        total_profit = 0
        buy_total = 0
        for order in orders:
            total_quantity += order.quantity
            grand_total_amount += order.total_amount
            total_profit += order.profit
            buy_total += order.buy_rate
            ordered_by = '' + order.added_by.first_name + ' ' + order.added_by.last_name + ''
            writer.writerow([order.customer_name, order.phone_no, order.address, order.product, order.quantity,
                             order.price, order.delivery_charge, order.total_amount, order.buy_rate,
                             order.profit, order.order_date, ordered_by, order.updated_by])
        writer.writerow(['', '', '', '', total_quantity, '', '', grand_total_amount, buy_total, total_profit])
        return response

    context = {
        'tittle': 'Order Report',
        'button_name': 'Export',
        'today': now,
    }
    return render(request, 'report/order_report.html', context)


@login_required
def profit_loss_report(request):
    date_from = request.POST.get('date_from')
    date_to = request.POST.get('date_to')
    orders = Order.objects.filter(order_date__range=[date_from, date_to])
    print(orders)

    context = {
        'tittle': 'Profit/Loss Report'
    }
    return render(request, 'report/profit_loss_report.html', context)


@login_required
def insight(request):
    date_from = request.POST.get('date_from')
    date_to = request.POST.get('date_to')
    orders = Order.objects.filter(order_date__range=[date_from, date_to])
    print(orders)

    context = {
        'tittle': 'Business Insight'
    }
    return render(request, 'report/insight.html', context)