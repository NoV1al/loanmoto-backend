from django.db import transaction
from decimal import Decimal
from .models import Loan, LoanApplication
from payments.models import PaymentSchedule


def approve_loan(application_id, interest_rate, duration_months):
    with transaction.atomic():

        application = LoanApplication.objects.select_for_update().get(
            id=application_id,
            status=LoanApplication.Status.PENDING
        )

        principal = application.amount_requested
        interest = (principal * interest_rate) / Decimal("100")
        total_payable = principal + interest
        monthly_due = total_payable / duration_months

        loan = Loan.objects.create(
            application=application,
            principal=principal,
            interest_rate=interest_rate,
            total_payable=total_payable,
            monthly_due=monthly_due,
            remaining_balance=total_payable,
        )

        generate_payment_schedule(loan, duration_months)

        application.status = LoanApplication.Status.APPROVED
        application.save()

        return loan

from datetime import timedelta
from django.utils import timezone


def generate_payment_schedule(loan, duration_months):
    for month in range(duration_months):
        PaymentSchedule.objects.create(
            loan=loan,
            due_date=timezone.now().date() + timedelta(days=30 * (month + 1)),
            amount_due=loan.monthly_due
        )