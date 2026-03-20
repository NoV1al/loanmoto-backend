from django.urls import path, include
from loans.views import LoanListView, LoanDetailView, ApproveLoanView

urlpatterns = [
    path('', LoanListView.as_view(), name='loan-list'),
    path('<int:pk>/', LoanDetailView.as_view(), name='loan-detail'),
    path('<int:application_id>/approve/', ApproveLoanView.as_view(), name='loan-approve'),
    path("api/notifications/", include("notifications.urls")),
]