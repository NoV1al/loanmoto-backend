from django.shortcuts import render

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from accounts.permissions import require_role, enforce_loan_access
from loans.models import LoanApplication, Loan
from loans.services import approve_loan, get_all_loans_for_user
from loans.serializers import LoanApplicationSerializer, LoanSerializer

class LoanListView(generics.ListAPIView):
    serializer_class = LoanSerializer

    def get_queryset(self):
        user = self.request.user
        return get_all_loans_for_user(user)

class LoanDetailView(generics.RetrieveAPIView):
    serializer_class = LoanSerializer
    queryset = Loan.objects.all()

    def get_object(self):
        loan = super().get_object()
        enforce_loan_access(self.request.user, loan)
        return loan

class ApproveLoanView(APIView):
    def post(self, request, application_id):
        user = request.user
        require_role(user, [user.Role.GM])
        loan = approve_loan(application_id, interest_rate=10, duration_months=12, user=user)
        return Response({"loan_id": loan.id, "status": "approved"})
