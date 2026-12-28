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

    def has_permission(self):
        return super().has_permission() or self.request.user.has_perm('crm.view_all_customers')

    def get_queryset(self):
        customers = Customer.visible_to(self.request.user).order_by(*self.ordering)

        search = self.request.GET.get('filter', '').strip()
        if search:
            customers = customers.filter(
                Q(name__icontains=search) | Q(phone_no__icontains=search)
                | Q(email__icontains=search) | Q(address__icontains=search)
            )
        return customers
