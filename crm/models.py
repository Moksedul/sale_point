from django.contrib.auth.models import User
from django.db import models


class Customer(models.Model):
    class Meta:
        permissions = [('view_all_customers', 'Can view all customers')]

    @classmethod
    def visible_to(cls, user):
        if user.is_staff or user.has_perm('crm.view_all_customers'):
            return cls.objects.all()
        return cls.objects.filter(added_by=user)

    name = models.CharField(max_length=200)
    phone_no = models.CharField(max_length=20, unique=True)
    email = models.EmailField(max_length=254, unique=True, null=True, blank=True)
    address = models.TextField(max_length=1000)
    added_by = models.ForeignKey(User, on_delete=models.Empty,
                                 null=True, blank=True, related_name='customer_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.Empty,
                                   null=True, blank=True, related_name='customer_updated_by')
    time_stamp = models.DateTimeField(auto_now_add=True, null=True)
    updated_time = models.DateTimeField(auto_now=True, null=True)

    def __str__(self):
        return f"{self.name}. You are {self.phone_no}"
