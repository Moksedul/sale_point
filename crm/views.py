from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Q
from django.views.generic import ListView

from .models import Customer


class CustomerList(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Customer
    permission_required = 'crm.view_customer'
    ordering = ('name', 'pk')
    paginate_by = 25
    extra_context = {'tittle': 'Customer List'}

    def get_queryset(self):
        customers = super().get_queryset()
        if not self.request.user.is_staff:
            customers = customers.filter(added_by=self.request.user)

        search = self.request.GET.get('filter', '').strip()
        if search:
            customers = customers.filter(
                Q(name__icontains=search) | Q(phone_no__icontains=search)
                | Q(email__icontains=search) | Q(address__icontains=search)
            )
        return customers
