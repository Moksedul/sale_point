from django.shortcuts import render


def order_report(request):
    date_from = request.POST.get('date_from')
    date_to = request.POST.get('date_to')
    formate = request.POST.get('formate')

    context = {
        'tittle': 'Order Report',
        'button_name': 'Export'
    }
    return render(request, 'report/order_report.html', context)

