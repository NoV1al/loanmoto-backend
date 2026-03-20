from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from analytics.services import (
    get_total_loans_issued,
    get_total_interest_revenue,
    get_delinquency_rate,
    get_risk_distribution,
    export_loans_csv
)
from analytics.serializers import DashboardSerializer

class DashboardView(APIView):
    def get(self, request):
        require_role(request.user, [request.user.Role.GM, request.user.Role.TREASURER])
        data = {
            "total_loans_issued": get_total_loans_issued(),
            "total_interest_revenue": get_total_interest_revenue(),
            "delinquency_rate": get_delinquency_rate(),
            "risk_distribution": {x['category']: x['total'] for x in get_risk_distribution()}
        }
        serializer = DashboardSerializer(data)
        return Response(data)

class ExportLoansCSVView(APIView):
    def get(self, request):
        require_role(request.user, [request.user.Role.GM, request.user.Role.TREASURER])
        return export_loans_csv()