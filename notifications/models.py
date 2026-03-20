from django.db import models

from django.db import models
from accounts.models import User


class Notification(models.Model):

    class Type(models.TextChoices):
        LOAN_APPROVED = "LOAN_APPROVED", "Loan Approved"
        PAYMENT_RECORDED = "PAYMENT_RECORDED", "Payment Recorded"
        PAYMENT_REMINDER = "PAYMENT_REMINDER", "Payment Reminder"
        LOAN_OVERDUE = "LOAN_OVERDUE", "Loan Overdue"

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    type = models.CharField(max_length=50, choices=Type.choices)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.type}"
