from rest_framework import serializers
from payments.models import Payment, PaymentSchedule
from loans.serializers import LoanSerializer

class PaymentSerializer(serializers.ModelSerializer):
    loan = LoanSerializer(read_only=True)
    recorded_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'loan', 'amount_paid', 'payment_date', 'recorded_by', 'is_late']

class PaymentScheduleSerializer(serializers.ModelSerializer):
    loan = LoanSerializer(read_only=True)

    class Meta:
        model = PaymentSchedule
        fields = ['id', 'loan', 'due_date', 'amount_due', 'status', 'created_at']