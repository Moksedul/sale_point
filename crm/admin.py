from django.contrib import admin

from crm.models import Customer


class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'time_stamp', 'name', 'phone_no',
                    'email', 'added_by', 'updated_by', 'updated_time')

    def get_fields(self, request, obj=None):
        fields = super(CustomerAdmin, self).get_fields(request, obj)
        fields.remove('added_by')
        fields.remove('updated_by')
        return fields

    def save_model(self, request, obj, form, change):
        if not change:
            obj.added_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


admin.site.register(Customer, CustomerAdmin)