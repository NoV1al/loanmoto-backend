from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import UserCredential
from accounts.services import approve_user_verification



class UploadCredentialView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        file = request.FILES.get("file")
        type = request.data.get("type")

        credential = UserCredential.objects.create(
            user=request.user,
            file=file,
            type=type
        )

        return Response({"message": "Uploaded successfully"})
    

class ApproveUserView(APIView):

    def post(self, request, user_id):
        user = approve_user_verification(user_id, request.user)
        return Response({"status": "approved"})