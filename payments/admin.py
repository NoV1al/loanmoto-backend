from django.contrib import admin
from .models import PaymentSchedule,Payment
admin.site.register(PaymentSchedule)
admin.site.register(Payment)