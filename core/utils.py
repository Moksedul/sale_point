from itertools import chain
from django.http import JsonResponse
from sale.models import Order


def autocomplete_search_customer(request):
    if request.user.is_staff:
        orders = Order.objects.all()
    else:
        orders = Order.objects.filter(added_by=request.user)
    data = []

    if 'term' in request.GET:
        term = request.GET.get('term')
        qs1 = orders.filter(customer_name__contains=term)
        qs2 = orders.filter(phone_no__contains=term)
        data1 = [item.customer_name for item in qs1]
        data2 = [item.phone_no for item in qs2]
        data = list(chain(data1, data2))
    return JsonResponse(data, safe=False)
