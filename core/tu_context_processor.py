from setting.models import Business


def include_business(request):
    business = Business.objects.all().last()
    return {'business': business}

