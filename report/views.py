import csv
from datetime import timedelta, date

from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, F, Sum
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


@login_required
@permission_required('report.view_orderreport', raise_exception=True)
def insight(request):
    today = date.today()
    if request.GET.get('period') == 'year':
        date_from = (today - timedelta(days=364)).isoformat()
        date_to = today.isoformat()
    else:
        date_from = request.POST.get('date_from') or (today - timedelta(days=30)).isoformat()
        date_to = request.POST.get('date_to') or today.isoformat()
    period = (date_from, date_to)

    active = Order.objects.filter(order_date__range=period, canceled=False, returned=False)
    orders = active.filter(confirmed=True)
    line_amount = F('orderitem__quantity') * F('orderitem__price')

    # Keep each one-to-many relation in its own query. Joining payments to
    # items would count each payment once per item on the same invoice.
    totals = orders.aggregate(
        count=Count('pk'),
        delivery=Sum('delivery_charge', default=0),
        delivery_cost=Sum('delivery_charge_paid', default=0),
        discounts=Sum('discount', default=0),
    )
    items = orders.aggregate(
        sales=Sum(line_amount, default=0),
        cost=Sum(F('orderitem__quantity') * F('orderitem__product_stock__purchase_item__price'), default=0),
    )
    payments = orders.aggregate(total=Sum('orderpayment__paid_amount', default=0))['total']
    refunds = orders.aggregate(total=Sum('orderrefund__refund_amount', default=0))['total']
    receivable = items['sales'] + totals['delivery'] - totals['discounts']
    order_profit = receivable - items['cost'] - totals['delivery_cost']
    order_info = {
        'total': totals['count'],
        'order_total_receivable': round(receivable, 2),
        'order_total_received': round(payments - refunds, 2),
        'pending_orders': active.filter(confirmed=False).count(),
    }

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
        'date_from': date_from,
        'date_to': date_to,
        'order_info': order_info,
        'purchase_info': purchase_info,
        'expanse_info': expanse_info,
        'order_profit': round(order_profit, 2),
        'over_all_profit': round(order_profit - expanse_info['total_amount'], 2),
        'recent_orders': recent_orders,
    }
    return render(request, 'report/insight.html', context)
