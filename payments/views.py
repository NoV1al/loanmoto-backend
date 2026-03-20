from django.shortcuts import render

from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from accounts.permissions import require_role, enforce_payment_access
from payments.models import Payment, PaymentSchedule
from payments.services import record_payment, get_all_payments_for_user, get_all_schedules_for_user
from payments.serializers import PaymentSerializer, PaymentScheduleSerializer

class PaymentListView(generics.ListAPIView):
    serializer_class = PaymentSerializer

    def get_queryset(self):
        return get_all_payments_for_user(self.request.user)

class PaymentScheduleListView(generics.ListAPIView):
    serializer_class = PaymentScheduleSerializer

    def get_queryset(self):
        return get_all_schedules_for_user(self.request.user)

class RecordPaymentView(APIView):
    def post(self, request):
        user = request.user
        require_role(user, [user.Role.BOOKKEEPER])
        loan_id = request.data.get("loan_id")
        amount = request.data.get("amount")
        payment = record_payment(loan_id, amount, user)
        return Response({"payment_id": payment.id, "status": "recorded"})