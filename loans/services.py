from django.db import transaction
from decimal import Decimal
from .models import Loan, LoanApplication
from payments.models import PaymentSchedule
from django.utils import timezone
from datetime import timedelta
from audit.services import log_action
from accounts.permissions import require_role
from accounts.models import User


def generate_payment_schedule(loan, duration_months):
    for month in range(duration_months):
        PaymentSchedule.objects.create(
            loan=loan,
            due_date=timezone.now().date() + timedelta(days=30 * (month + 1)),
            amount_due=loan.monthly_due
        )

def mark_loan_defaulted(system_user):
    """
    Marks loans as DEFAULTED if they have 3 or more overdue schedules.
    """

    with transaction.atomic():

        loans = Loan.objects.filter(
            status=Loan.Status.ACTIVE
        )

        defaulted_loans = []

        for loan in loans:

            overdue_count = PaymentSchedule.objects.filter(
                loan=loan,
                status=PaymentSchedule.Status.OVERDUE
            ).count()

            if overdue_count >= 3:

                old_data = {
                    "status": loan.status,
                    "remaining_balance": str(loan.remaining_balance)
                }

                loan.status = Loan.Status.DEFAULTED
                loan.save()

                new_data = {
                    "status": loan.status,
                    "overdue_schedules": overdue_count
                }

                log_action(system_user, "Loan Defaulted", loan, old_data, new_data)

                defaulted_loans.append(loan.id)

        return defaulted_loans


def approve_loan(application_id, interest_rate, duration_months, user):
    from loans.models import LoanApplication
    from payments.models import PaymentSchedule
    from loans.models import Loan
    from django.db import transaction
    from decimal import Decimal
    from django.utils import timezone
    from datetime import timedelta
    from notifications.services import create_notification
    from notifications.models import Notification

    require_role(user, [User.Role.GM])

    with transaction.atomic():
        
        application = LoanApplication.objects.select_for_update().get(id=application_id)
        if application.status != LoanApplication.Status.PENDING:
            raise ValueError("Loan already processed.")

        # Capture old data for audit
        old_data = {
            "status": application.status,
            "amount_requested": str(application.amount_requested)
        }

        # Calculate loan
        principal = application.amount_requested
        interest = (principal * interest_rate) / Decimal("100")
        total_payable = principal + interest
        monthly_due = total_payable / duration_months

        # Create loan
        loan = Loan.objects.create(
            application=application,
            principal=principal,
            interest_rate=interest_rate,
            total_payable=total_payable,
            monthly_due=monthly_due,
            remaining_balance=total_payable
        )

        # Generate schedule
        for month in range(duration_months):
            PaymentSchedule.objects.create(
                loan=loan,
                due_date=timezone.now().date() + timedelta(days=30 * (month + 1)),
                amount_due=loan.monthly_due
            )

        # Update application
        application.status = LoanApplication.Status.APPROVED
        application.save()

        # Log audit
        new_data = {
            "status": application.status,
            "loan_id": loan.id,
            "total_payable": str(loan.total_payable)
        }
        log_action(user, "Loan Approved", application, old_data, new_data)

        create_notification (
            application.member,
            f"Your loan application #{application.id} has been approved.",
            Notification.Type.LOAN_APPROVED
        )

        return loan
    

def get_all_loans_for_user(user):
    """
    Returns queryset of loans user is allowed to see.
    """

    # GM / Treasurer see everything
    if user.role in [User.Role.GM, User.Role.TREASURER]:
        return Loan.objects.all()

    # Bookkeeper sees all loans (or restrict if needed)
    if user.role == User.Role.BOOKKEEPER:
        return Loan.objects.all()

    # Member sees only their own loans
    if user.role == User.Role.MEMBER:
        return Loan.objects.filter(application__user=user)

    return Loan.objects.none()

def reject_loan(application_id, user):
    """
    Rejects a pending loan application.
    Only GM can perform this action.
    """

    require_role(user, [User.Role.GM])

    with transaction.atomic():

        application = LoanApplication.objects.select_for_update().get(id=application_id)

        if application.status != LoanApplication.Status.PENDING:
            raise ValueError("Loan already processed.")

        # Capture old data
        old_data = {
            "status": application.status,
            "amount_requested": str(application.amount_requested)
        }

        # Update status
        application.status = LoanApplication.Status.REJECTED
        application.save()

        # Audit log
        new_data = {
            "status": application.status
        }

        log_action(user, "Loan Rejected", application, old_data, new_data)

        return application