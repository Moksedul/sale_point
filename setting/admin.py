from django.contrib import admin

from setting.models import *


class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ('category', 'attribute', 'value')


admin.site.register(Business)
admin.site.register(Product)
admin.site.register(Attribute)
admin.site.register(AttributeValue, AttributeValueAdmin)
admin.site.register(ProductCategory)
admin.site.register(Unit)
admin.site.register(Currency)
admin.site.register(DeliveryVendor)
admin.site.register(ProductAttributeValue)
admin.site.register(PaymentMethod)


