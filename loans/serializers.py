from rest_framework import serializers
from loans.models import LoanApplication, Loan

class LoanApplicationSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = LoanApplication
        fields = ['id', 'user', 'amount_requested', 'status']

class LoanSerializer(serializers.ModelSerializer):
    application = LoanApplicationSerializer(read_only=True)

    class Meta:
        model = Loan
        fields = [
            'id', 'application', 'principal', 'interest_rate',
            'total_payable', 'monthly_due', 'remaining_balance', 'status'
        ]