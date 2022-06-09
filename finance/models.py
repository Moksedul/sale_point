from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.timezone import now


class Investor(models.Model):
    investor_name = models.CharField(max_length=500)
    phone_no = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return str(self.investor_name)


class Investment(models.Model):
    invested_by = models.ForeignKey(Investor, on_delete=models.PROTECT)
    date = models.DateField(default=now)
    amount = models.FloatField()
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                 related_name='investment_added_by', blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                   related_name='investment_updated_by', blank=True)
    added_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    remarks = models.CharField(max_length=1000, null=True, blank=True)

    def __str__(self):
        return str(self.pk) + '-' + str(self.invested_by) + ' ' + str(self.date)

    @staticmethod
    def get_absolute_url():
        return reverse('investment-list')


class Expanse(models.Model):
    descriptions = models.CharField(max_length=500)
    date = models.DateField(default=now)
    amount = models.FloatField()
    remarks = models.CharField(max_length=1000, null=True, blank=True)
    added_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                 related_name='expanse_added_by', blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.Empty, null=True,
                                   related_name='expanse_updated_by', blank=True)
    added_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.pk) + '-' + str(self.descriptions) + ' ' + str(self.amount)

    @staticmethod
    def get_absolute_url():
        return reverse('expanse-list')
