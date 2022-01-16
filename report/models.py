from django.db import models


class OrderReport(models.Model):
    date_from = models.DateField()
    date_to = models.DateField()
    time_stamp = models.DateTimeField(auto_now_add=True)
    generated_by = models.CharField(max_length=50)