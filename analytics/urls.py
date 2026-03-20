from django.urls import path
from analytics.views import DashboardView, ExportLoansCSVView

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('export/', ExportLoansCSVView.as_view(), name='export-loans'),
]