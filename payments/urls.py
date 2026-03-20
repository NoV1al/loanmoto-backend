from django.urls import path
from payments.views import PaymentListView, PaymentScheduleListView, RecordPaymentView

urlpatterns = [
    path('', PaymentListView.as_view(), name='payment-list'),
    path('record/', RecordPaymentView.as_view(), name='record-payment'),
    path('schedules/', PaymentScheduleListView.as_view(), name='schedule-list'),
]