from loans.models import Loan, Loan
from payments.models import Payment, PaymentSchedule
from .models import RiskAssessment
from django.utils import timezone
from accounts.permissions import require_role
from accounts.models import User
from django.db.models import Sum, F, Count
from analytics.models import RiskAssessment
import csv
from django.http import HttpResponse


def calculate_risk_score(user):
    require_role(user, [User.Role.GM, User.Role.TREASURER])

    loans = Loan.objects.filter(application__member=user)
    total_loans = loans.count()
    late_payments = Payment.objects.filter(loan__in=loans, is_late=True).count()
    score = 100

    if total_loans == 0:
        score = 100
    else:
        penalty = (late_payments / total_loans) * 50  # up to 50 point penalty
        score = max(0, int(100 - penalty))

    # Determine category
    if score >= 80:
        category = "Low Risk"
    elif score >= 50:
        category = "Medium Risk"
    else:
        category = "High Risk"

    assessment = RiskAssessment.objects.create(
        member=user,
        score=score,
        category=category,
        evaluated_on=timezone.now()
    )

    return assessment


def get_total_loans_issued():
    """
    Returns total principal amount issued in loans.
    """

    result = Loan.objects.aggregate(
        total_loans=Sum("principal")
    )

    return result["total_loans"] or 0


def get_total_interest_revenue():
    """
    Calculates total interest revenue from all loans.
    """

    result = Loan.objects.aggregate(
        interest_revenue=Sum(
            F("total_payable") - F("principal")
        )
    )

    return result["interest_revenue"] or 0



def get_delinquency_rate():
    """
    Percentage of loans with overdue payments.
    """

    total_loans = Loan.objects.count()

    if total_loans == 0:
        return 0

    overdue_loans = Loan.objects.filter(
        paymentschedule__status=PaymentSchedule.Status.OVERDUE
    ).distinct().count()

    rate = (overdue_loans / total_loans) * 100

    return round(rate, 2)


def get_risk_distribution():
    """
    Returns count of loans by risk category.
    """

    distribution = RiskAssessment.objects.values(
        "risk_category"
    ).annotate(
        total=Count("id")
    )

    return list(distribution)


def export_loans_csv():
    """
    Exports loan data into a CSV file.
    """

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="loans_report.csv"'

    writer = csv.writer(response)

    # Header row
    writer.writerow([
        "Loan ID",
        "Borrower",
        "Principal",
        "Interest Rate",
        "Total Payable",
        "Remaining Balance",
        "Status"
    ])

    loans = Loan.objects.select_related("application__user").all()

    for loan in loans:
        writer.writerow([
            loan.id,
            loan.application.user.username,
            loan.principal,
            loan.interest_rate,
            loan.total_payable,
            loan.remaining_balance,
            loan.status
        ])

    return response

def calculate_member_risk(member):
    """
    Calculates borrower risk based on payment behavior.
    """

    loans = Loan.objects.filter(application__user=member)

    overdue_count = PaymentSchedule.objects.filter(
        loan__in=loans,
        status=PaymentSchedule.Status.OVERDUE
    ).count()

    late_payments = Payment.objects.filter(
        loan__in=loans,
        is_late=True
    ).count()

    active_loans = loans.filter(status=Loan.Status.ACTIVE).count()

    # Risk scoring logic
    score = 100

    score -= overdue_count * 15
    score -= late_payments * 10
    score -= active_loans * 5

    if score < 0:
        score = 0

    # Risk category
    if score >= 80:
        category = "LOW"
    elif score >= 50:
        category = "MEDIUM"
    else:
        category = "HIGH"

    assessment = RiskAssessment.objects.create(
        member=member,
        score=score,
        category=category
    )

    return assessment








































# ________________________________________________--OPTIONAL
def get_member_dashboard(user):
    loans = Loan.objects.filter(application__member=user)
    total_due = sum([loan.remaining_balance for loan in loans])
    risk = RiskAssessment.objects.filter(member=user).order_by('-evaluated_on').first()
    return {
        "total_loans": loans.count(),
        "total_due": total_due,
        "latest_risk_score": risk.score if risk else None,
        "risk_category": risk.category if risk else None
    }