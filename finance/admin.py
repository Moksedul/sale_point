from django.contrib import admin
from .models import *


class InvestmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'date', 'invested_by', 'amount',
                    'added_by', 'updated_by', 'added_time', 'updated_time')

    def get_fields(self, request, obj=None):
        fields = super(InvestmentAdmin, self).get_fields(request, obj)
        fields.remove('added_by')
        fields.remove('updated_by')
        return fields

    def save_model(self, request, obj, form, change):
        if not change:
            obj.added_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


admin.site.register(Investment, InvestmentAdmin)
admin.site.register(Investor)

