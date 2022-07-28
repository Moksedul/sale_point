from django.db import models
from django.urls import reverse


class Business(models.Model):
    business_name = models.CharField(max_length=500)
    address = models.TextField(max_length=1000)
    phone_no = models.CharField(max_length=20)
    business_logo = models.ImageField(upload_to='business_logo', default='default.jpg')
    email = models.EmailField(max_length=254)

    def __str__(self):
        return str(self.business_name)


class Unit(models.Model):
    unit_name = models.CharField(max_length=15)

    def __str__(self):
        return str(self.unit_name)


class Currency(models.Model):
    currency_name = models.CharField(max_length=10)

    def __str__(self):
        return str(self.currency_name)


class DeliveryVendor(models.Model):
    vendor_name = models.CharField(max_length=200)
    account_user = models.CharField(max_length=200, null=True, blank=True)
    account_pass = models.CharField(max_length=200, null=True, blank=True)
    account_manager_name = models.CharField(max_length=200, null=True, blank=True)
    account_manager_phone = models.CharField(max_length=200, null=True, blank=True)

    def __str__(self):
        return str(self.vendor_name)


class Attribute(models.Model):
    attribute_name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.attribute_name

    @property
    def values(self):
        values = AttributeValue.objects.filter(attribute=self.pk)
        return values


class ProductCategory(models.Model):
    category_name = models.CharField(max_length=50, unique=True)
    attributes = models.ManyToManyField(Attribute)

    def __str__(self):
        return self.category_name


class AttributeValue(models.Model):
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE)
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    value = models.CharField(max_length=50)

    class Meta:
        unique_together = ('category', 'attribute', 'value',)

    def __str__(self):
        return str(self.attribute) + '-' + str(self.value)


class Product(models.Model):
    product_name = models.CharField(max_length=300)
    barcode = models.CharField(max_length=50, unique=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, null=True)
    unit = models.ForeignKey(Unit, on_delete=models.SET_NULL, null=True)
    currency = models.ForeignKey(Currency, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        descriptions_str = '|'
        for item in self.attributes:
            descriptions_str += '|' + str(item.attribute_value.value)
        return str(self.product_name) + ' ' + descriptions_str

    @staticmethod
    def get_absolute_url():
        return reverse('product-list')

    @property
    def attributes(self):
        attributes = ProductAttributeValue.objects.filter(product=self.pk)
        attributes = attributes.filter(attribute_name__in=self.category.attributes.all())
        return attributes


class ProductAttributeValue(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    attribute_name = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    attribute_value = models.ForeignKey(AttributeValue, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('product', 'attribute_name',)


class PaymentMethod(models.Model):
    payment_method_name = models.CharField(max_length=100)

    def __str__(self):
        return self.payment_method_name
