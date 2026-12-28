from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.timezone import now

from crm.models import Customer
from setting.models import Product, DeliveryVendor, PaymentMethod
from stock.models import StockInventory, StockEntry


class Order(models.Model):
    class Meta:
        permissions = [('view_all_orders', 'Can view all orders')]

    @classmethod
    def visible_to(cls, user):
        if user.is_staff or user.has_perm('sale.view_all_orders'):
            return cls.objects.all()
        return cls.objects.filter(added_by=user)

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, null=True, blank=True)
    delivery_vendor = models.ForeignKey(DeliveryVendor, on_delete=models.SET_NULL, null=True, blank=True)
    delivery_id = models.CharField(max_length=50, default='-')
    delivery_charge = models.FloatField(default=0)
    discount = models.FloatField(default=0)
    delivery_charge_paid = models.FloatField(default=0)
    order_date = models.DateField(default=now)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='order_updated_by')
    confirmed = models.BooleanField(default=False)
    delivered = models.BooleanField(default=False)
    paid = models.BooleanField(default=False)
    canceled = models.BooleanField(default=False)
    cancel_reason = models.TextField(max_length=500, null=True, blank=True)
    returned = models.BooleanField(default=False)
    return_reason = models.TextField(max_length=500, null=True, blank=True)
    comments = models.TextField(null=True, blank=True, max_length=500)

    def __str__(self):
        return str(self.pk)

    def save(self, *args, **kwargs):
        if self.confirmed and not self.returned and not self.canceled:
            for item in self.order_items:
                if not item.inventory_updated:
                    stock = StockEntry.objects.get(id=item.product_stock.id)
                    stock.remaining_qty -= item.quantity
                    stock.save()
                    inventory = StockInventory.objects.get(product=item.product)
                    inventory.sold_quantity += item.quantity
                    inventory.save()
                    item.inventory_updated = True
                    item.save()
        elif self.returned or self.canceled:
            for item in self.order_items:
                if item.inventory_updated:
                    stock = StockEntry.objects.get(id=item.product_stock.id)
                    stock.remaining_qty += item.quantity
                    stock.save()
                    inventory = StockInventory.objects.get(product=item.product)
                    inventory.sold_quantity -= item.quantity
                    inventory.save()
                    item.inventory_updated = False
                    item.save()

        super(Order, self).save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        for item in self.order_items:
            if item.inventory_updated:
                stock = StockEntry.objects.get(id=item.product_stock.id)
                stock.remaining_qty += item.quantity
                stock.save()
                inventory = StockInventory.objects.get(product=item.product)
                inventory.sold_quantity -= item.quantity
                inventory.save()
        super(Order, self).delete()

    @property
    def order_no(self):
        return f'QDS-INV-{self.order_date.year}-{self.order_date.month}-{self.pk}'

    @property
    def order_items(self):
        order_items = OrderItem.objects.filter(order_no=self.pk)
        return order_items

    @property
    def order_payments(self):
        order_payments = OrderPayment.objects.filter(order=self.pk)
        return order_payments

    @property
    def order_refunds(self):
        order_refunds = OrderRefund.objects.filter(order=self.pk)
        return order_refunds

    @property
    def refund_amount(self):
        refund_amount = 0
        for item in self.order_refunds:
            refund_amount += item.refund_amount
        return refund_amount

    @property
    def payment_received(self):
        payment_received = 0
        for item in self.order_payments:
            payment_received += item.paid_amount
        return payment_received

    @property
    def total_amount(self):
        total_amount = 0
        for item in self.order_items:
            total_amount += item.amount
        return total_amount

    @property
    def grand_total(self):
        grand_total = self.total_amount - self.discount + self.delivery_charge
        return grand_total

    @property
    def due(self):
        if self.canceled or self.returned:
            return 0
        else:
            return self.grand_total - self.payment_received

    @property
    def profit(self):
        product_profit = 0
        delivery_charge_profit = self.delivery_charge - self.delivery_charge_paid
        for item in self.order_items:
            product_profit += item.profit

        total_profit = product_profit + delivery_charge_profit - self.discount

        return total_profit

    @staticmethod
    def get_absolute_url():
        return reverse('order-list')


class OrderItem(models.Model):
    order_no = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_stock = models.ForeignKey(StockEntry, on_delete=models.PROTECT, null=True)
    quantity = models.FloatField()
    price = models.FloatField()
    inventory_updated = models.BooleanField(default=False)

    def delete(self, using=None, keep_parents=False):
        if self.inventory_updated:
            stock = StockEntry.objects.get(id=self.product_stock.id)
            stock.remaining_qty += self.quantity
            stock.save()
            inventory = StockInventory.objects.get(product=self.product)
            inventory.sold_quantity -= self.quantity
            inventory.save()
        super(OrderItem, self).delete()

    @property
    def amount(self):
        return self.price * self.quantity

    @property
    def profit(self):
        buy_amount = self.product_stock.purchase_item.price
        buy_amount = buy_amount * self.quantity
        sale_amount = self.amount
        profit = sale_amount - buy_amount
        return profit


class OrderPayment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    paid_amount = models.FloatField(default=0)


class OrderRefund(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    refund_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    refund_amount = models.FloatField()
    refund_date = models.DateField(default=now)
    time_stamp = models.DateTimeField(auto_now_add=True)
    time_updated = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='refund_added_by')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='refund_updated_by')

