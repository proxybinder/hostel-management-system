from django.contrib import admin
from .models import FeeRecord

admin.site.register(FeeRecord)

class FeeRecordAdmin(admin.ModelAdmin):
    readonly_fields = ('receipt_no',) 
    fields = ('student', 'amount', 'due_date', 'paid_date', 'status', 'receipt_no', 'description')