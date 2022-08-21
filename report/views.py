import csv
from datetime import timedelta, date

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.timezone import now

from finance.models import Expanse
from purchase.models import Purchase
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
    if not date_from and not date_to or date_from == '' and date_to == '':
        date_to = date.today()
        date_from = date.today() - timedelta(days=30)

    orders = Order.objects.filter(order_date__range=[date_from, date_to])
    recent_orders = Order.objects.filter(order_date__range=[(date.today() - timedelta(days=7)), date.today()]).order_by('-id')
    pending_orders = orders.filter(confirmed=False)
    orders = orders.filter(confirmed=True, canceled=False, returned=False)
    order_total_receivable = 0
    order_total_received = 0
    order_profit = 0
    over_all_profit = 0

    for item in orders:
        order_total_receivable += item.grand_total
        order_total_received += item.payment_received - item.refund_amount
        order_profit += item.profit
    order_info = {
        'total': orders.count(),
        'order_total_receivable': order_total_receivable,
        'order_total_received': order_total_received,
        'pending_orders': pending_orders.count(),
    }

    purchases = Purchase.objects.filter(date__range=[date_from, date_to])
    total_payable = 0
    paid_amount = 0
    for item in purchases:
        total_payable += item.total_amount
        paid_amount += item.paid_amount
    purchase_info = {
        'total_purchase': purchases.count(),
        'total_payable': total_payable,
        'paid_amount': paid_amount,
    }

    expanses = Expanse.objects.filter(date__range=[date_from, date_to])
    expanse_amount = 0
    for item in expanses:
        expanse_amount += item.amount
    expanse_info = {
        'total_expanse': expanses.count(),
        'total_amount': expanse_amount,
    }

    over_all_profit = order_profit - expanse_amount
    over_all_profit = round(over_all_profit, 2)

    context = {
        'tittle': 'Business Insight',
        'order_info': order_info,
        'purchase_info': purchase_info,
        'expanse_info': expanse_info,
        'order_profit': order_profit,
        'over_all_profit': over_all_profit,
        'recent_orders': recent_orders,
    }
    return render(request, 'report/insight.html', context)