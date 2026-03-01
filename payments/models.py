from django.db import models

class PaymentSchedule(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        OVERDUE = "OVERDUE", "Overdue"

    loan = models.ForeignKey(
        "loans.Loan",
        on_delete=models.PROTECT,
        related_name="schedules"
    )

    due_date = models.DateField()
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

class Meta:
    constraints = [
        models.CheckConstraint(
            check=models.Q(principal__gt=0),
            name="principal_gt_zero"
        ),
        models.CheckConstraint(
            check=models.Q(interest_rate__gte=0),
            name="interest_non_negative"
        ),
    ]