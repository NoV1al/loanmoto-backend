from rest_framework import serializers

class DashboardSerializer(serializers.Serializer):
    total_loans_issued = serializers.FloatField()
    total_interest_revenue = serializers.FloatField()
    delinquency_rate = serializers.FloatField()
    risk_distribution = serializers.DictField()