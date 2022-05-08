from django.contrib.auth.mixins import LoginRequiredMixin
# from django.shortcuts import render
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from finance.forms import InvestmentForm
from finance.models import Investment, Investor


class InvestmentList(LoginRequiredMixin, ListView):
    model = Investment
    template_name = 'investment/investment_list.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        investors = Investor.objects.all()

        investor_contains = self.request.GET.get('investor')
        if investor_contains is None:
            investor_contains = 'Select Investor'

        context['investors'] = investors
        context['investor_selected'] = investor_contains
        context['tittle'] = 'Investments'
        return context

    def get_queryset(self):
        investments = Investment.objects.all().order_by('-id')
        investor_contains = self.request.GET.get('investor')

        if investor_contains != 'Select Investor' and investor_contains is not None:
            investor = Investor.objects.get(investor_name=investor_contains)
            investments = investments.filter(invested_by=investor)

        return investments


class InvestmentCreate(LoginRequiredMixin, CreateView):
    form_class = InvestmentForm
    template_name = 'finance/investment_form.html'

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Add Investment'
        context['button_name'] = 'Save'
        context['tittle'] = 'Add Investment | Sale Point'
        return context


class InvestmentUpdate(LoginRequiredMixin, UpdateView):
    model = Investment
    form_class = InvestmentForm
    template_name = 'finance/investment_form.html'

    def form_valid(self, form):
        if not form.instance.added_by:
            form.instance.added_by = self.request.user
        form.instance.updated_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Investment'
        context['button_name'] = 'Update'
        context['tittle'] = 'Update Investment | Sale Point'
        return context


class InvestmentDelete(LoginRequiredMixin, DeleteView):
    model = Investment
    template_name = 'main/confirm_delete.html'
    success_url = '/investment_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Investment'
        context['tittle'] = 'Investment Delete'
        context['cancel_url'] = '/investment_list'
        return context