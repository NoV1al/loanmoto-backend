from django.contrib import admin
from .models import LoanApplication, Loan

admin.site.register(LoanApplication)
admin.site.register(Loan)