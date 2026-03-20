from django.db import models
from loans.models import Loan

class PaymentSchedule(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        OVERDUE = "OVERDUE", "Overdue"

    loan = models.ForeignKey(Loan, on_delete=models.PROTECT, related_name="schedules")
    due_date = models.DateField()
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

from django.conf import settings

class Payment(models.Model):
    loan = models.ForeignKey('loans.Loan', on_delete=models.PROTECT, related_name="payments")
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    is_late = models.BooleanField(default=False)

    def __str__(self):
        return f"Payment {self.id} - Loan {self.loan.id} - {self.amount_paid}"