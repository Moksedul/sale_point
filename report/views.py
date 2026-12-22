import csv
from datetime import timedelta, date

from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, F, Q, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.timezone import now

from finance.models import Expanse
from purchase.models import Purchase
from sale.models import Order


def order_report(request):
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

    context = {
        'tittle': 'Profit/Loss Report'
    }
    return render(request, 'report/profit_loss_report.html', context)


def daily_sales(orders, line_amount):
    # Group each related table separately so multiple payments never multiply item totals.
    days = orders.values('order_date')
    items = {
        row['order_date']: row for row in days.annotate(
            sales=Sum(line_amount, default=0),
            cost=Sum(F('orderitem__quantity') * F('orderitem__product_stock__purchase_item__price'), default=0),
        )
    }
    payments = dict(days.annotate(amount=Sum('orderpayment__paid_amount', default=0))
                    .values_list('order_date', 'amount'))
    refunds = dict(days.annotate(amount=Sum('orderrefund__refund_amount', default=0))
                   .values_list('order_date', 'amount'))

    for row in days.annotate(count=Count('pk'), delivery=Sum('delivery_charge'),
                             delivery_cost=Sum('delivery_charge_paid'), discounts=Sum('discount')):
        day = row['order_date']
        invoiced = items[day]['sales'] + row['delivery'] - row['discounts']
        yield {
            'date': day, 'orders': row['count'], 'invoiced': invoiced,
            'received': payments[day] - refunds[day],
            'profit': invoiced - items[day]['cost'] - row['delivery_cost'],
        }


@login_required
@permission_required('report.view_orderreport', raise_exception=True)
def insight(request):
    today = date.today()
    days = {'week': 7, 'year': 365}.get(request.GET.get('period'), 31)
    start, end = today - timedelta(days=days - 1), today
    error = None
    if request.method == 'POST':
        try:
            first = date.fromisoformat(request.POST.get('date_from', ''))
            last = date.fromisoformat(request.POST.get('date_to', ''))
            if first > last:
                raise ValueError
            start, end = first, last
        except ValueError:
            error = 'Choose a valid start and end date. Showing the default period.'
    period = (start, end)

    period_orders = Order.objects.filter(order_date__range=period)
    active = period_orders.filter(canceled=False, returned=False)
    line_amount = F('orderitem__quantity') * F('orderitem__price')
    sales = list(daily_sales(active.filter(confirmed=True), line_amount))
    receivable = sum(day['invoiced'] for day in sales)
    received = sum(day['received'] for day in sales)
    order_profit = sum(day['profit'] for day in sales)
    order_info = period_orders.aggregate(
        pending_orders=Count('pk', filter=Q(confirmed=False, canceled=False, returned=False)),
        canceled=Count('pk', filter=Q(canceled=True, returned=False)),
        returned=Count('pk', filter=Q(returned=True)),
        all_orders=Count('pk'),
    )
    confirmed = sum(day['orders'] for day in sales)
    order_info.update(total=confirmed, order_total_receivable=round(receivable, 2),
                      order_total_received=round(received, 2))

    purchases = Purchase.objects.filter(date__range=period)
    purchase_info = purchases.aggregate(
        total_purchase=Count('pk'), paid_amount=Sum('initial_payment', default=0),
    )
    purchase_info['total_payable'] = purchases.aggregate(
        total=Sum(F('purchaseitem__quantity') * F('purchaseitem__price'), default=0),
    )['total']
    expanse_info = Expanse.objects.filter(date__range=period).aggregate(
        total_expanse=Count('pk'), total_amount=Sum('amount', default=0),
    )

    recent_orders = (
        Order.objects.filter(order_date__range=(today - timedelta(days=7), today))
        .select_related('customer')
        .annotate(invoice_total=Sum(line_amount, default=0) + F('delivery_charge') - F('discount'))
        .order_by('-id')
    )

    context = {
        'tittle': 'Business Insight',
        'date_from': start, 'date_to': end, 'date_error': error,
        'sales': sales,
        'average': receivable / confirmed if confirmed else None,
        'collected': received / receivable * 100 if receivable else None,
        'margin': (order_profit - expanse_info['total_amount']) / receivable * 100 if receivable else None,
        'order_info': order_info,
        'purchase_info': purchase_info,
        'expanse_info': expanse_info,
        'order_profit': round(order_profit, 2),
        'over_all_profit': round(order_profit - expanse_info['total_amount'], 2),
        'recent_orders': recent_orders,
    }
    return render(request, 'report/insight.html', context)
