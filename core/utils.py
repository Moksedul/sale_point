from itertools import chain
from django.http import JsonResponse

from crm.models import Customer
from sale.models import Order


def autocomplete_search_customer(request):
    if request.user.is_staff:
        orders = Customer.objects.all()
    else:
        orders = Customer.objects.filter(added_by=request.user)
    data = []

    if 'term' in request.GET:
        term = request.GET.get('term')
        qs1 = orders.filter(name__contains=term)
        qs2 = orders.filter(phone_no__contains=term)
        data1 = [item.name for item in qs1]
        data2 = [item.phone_no for item in qs2]
        data = list(chain(data1, data2))
    return JsonResponse(data, safe=False)


def select_customer(request):
    phone_no = request.GET.get('phone_no')
    if phone_no:
        customer = Customer.objects.get(phone_no=phone_no)
        data = {
            'customer_name': customer.name,
            'customer_email': customer.email,
            'customer_address': customer.address,
        }
    else:
        data = {}
    return JsonResponse(data=data, safe=False)
