from django.contrib.auth.mixins import LoginRequiredMixin
# from django.shortcuts import render
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from finance.forms import InvestmentForm, ExpanseForm
from finance.models import Investment, Investor, Expanse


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
    template_name = 'main/general_form.html'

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
    template_name = 'main/general_form.html'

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


class ExpanseList(LoginRequiredMixin, ListView):
    model = Expanse
    template_name = 'finance/expanse_list.html'
    context_object_name = 'objects'
    ordering = '-id'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')

        context['date_from'] = date_from
        context['date_to'] = date_to
        context['tittle'] = 'Expanses'
        return context

    def get_queryset(self):
        expanses = Expanse.objects.all().order_by('-id')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')

        if date_from and date_to:
            expanses = expanses.filter(date__range=(date_from, date_to))
        elif date_to:
            expanses = expanses.filter(date=date_to)
        elif date_from:
            expanses = expanses.filter(date=date_from)

        return expanses


class ExpanseCreate(LoginRequiredMixin, CreateView):
    form_class = ExpanseForm
    template_name = 'main/general_form.html'

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Add Expanse'
        context['button_name'] = 'Save'
        context['tittle'] = 'Add Expanse | Sale Point'
        return context


class ExpanseUpdate(LoginRequiredMixin, UpdateView):
    model = Expanse
    form_class = ExpanseForm
    template_name = 'main/general_form.html'

    def form_valid(self, form):
        if not form.instance.added_by:
            form.instance.added_by = self.request.user
        form.instance.updated_by = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form_name'] = 'Update Expanse'
        context['button_name'] = 'Update'
        context['tittle'] = 'Update Expanse | Sale Point'
        return context


class ExpanseDelete(LoginRequiredMixin, DeleteView):
    model = Expanse
    template_name = 'main/confirm_delete.html'
    success_url = '/expanse_list'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = 'Expanse'
        context['tittle'] = 'Expanse Delete'
        context['cancel_url'] = '/expanse_list'
        return context