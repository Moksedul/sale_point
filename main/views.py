from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required()
def home(request):
    user = request.user
    context = {
        'tittle': 'Sale Point | Home',
        user: user,
    }
    return render(request, 'main/home.html', context)
