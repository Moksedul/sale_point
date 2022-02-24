from django.db import models


class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone_no = models.CharField(max_length=20)
    email = models.EmailField(max_length=254)
    address = models.TextField(max_length=1000)

    def __str__(self):
        return f"{self.name}. You are {self.phone_no}"
