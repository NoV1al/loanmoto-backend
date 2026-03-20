from django.test import TestCase
from decimal import Decimal

from accounts.models import User
from loans.models import LoanApplication
from loans.services import approve_loan

class LoanApprovalTest(TestCase):

    def setUp(self):
        # GM user
        self.gm = User.objects.create_user(
            username="gm",
            password="test",
            role=User.Role.GM
        )

        # Member applying for loan
        self.member = User.objects.create_user(
            username="member",
            password="test",
            role=User.Role.MEMBER
        )

        self.application = LoanApplication.objects.create(
            member=self.member,
            amount_requested=Decimal("10000")
        )

    def test_loan_approval_creates_loan(self):
        loan = approve_loan(
            application_id=self.application.id,
            interest_rate=10,
            duration_months=12,
            user=self.gm
        )

        self.assertEqual(loan.principal, Decimal("10000"))
        self.assertEqual(loan.application.status, LoanApplication.Status.APPROVED)