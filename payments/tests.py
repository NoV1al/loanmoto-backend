from django.test import TestCase
from decimal import Decimal

from accounts.models import User
from loans.models import LoanApplication
from loans.services import approve_loan
from payments.services import record_payment


class PaymentTest(TestCase):

    def setUp(self):

        self.gm = User.objects.create_user(
            username="gm",
            password="test",
            role=User.Role.GM
        )

        self.bookkeeper = User.objects.create_user(
            username="book",
            password="test",
            role=User.Role.BOOKKEEPER
        )

        self.member = User.objects.create_user(
            username="member",
            password="test",
            role=User.Role.MEMBER
        )

        # Use 'member' here to match your LoanApplication model
        app = LoanApplication.objects.create(
            member=self.member,
            amount_requested=Decimal("10000")
        )

        # Approve the loan
        self.loan = approve_loan(
            application_id=app.id,
            interest_rate=10,
            duration_months=12,
            user=self.gm
        )

    def test_payment_reduces_balance(self):

        # Record a payment of 1000
        record_payment(self.loan.id, Decimal("1000"), self.bookkeeper)

        # Refresh loan from database
        self.loan.refresh_from_db()

        # Check that remaining balance decreased
        self.assertLess(self.loan.remaining_balance, self.loan.total_payable)