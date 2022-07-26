from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from setting.models import Business


@login_required()
def home(request):
    user = request.user
    business = Business.objects.all().last()
    request.session['user_id'] = user.id
    request.session['usename'] = user.username

    context = {
        'tittle': 'Sale Point | Home',
        'business': business

    }
    return render(request, 'main/home.html', context)



