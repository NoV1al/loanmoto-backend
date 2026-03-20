from django.urls import path
from accounts.views import ApproveUserView

urlpatterns = [
    path('verify/<int:user_id>/approve/', ApproveUserView.as_view()),
]