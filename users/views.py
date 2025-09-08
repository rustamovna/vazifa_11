from django.shortcuts import render
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
import random

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListCreateAPIView, UpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import CustomUser
from .serializers import (
    ChangeInfoUserSerializer,
    SignUpSerializer,
    PhotoSerializer,
)

User = get_user_model()


class SignUpView(ListCreateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = SignUpSerializer
    permission_classes = [AllowAny]


class VerifyCodeApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get("code")
        user = request.user  

        if not code:
            return Response({"error": "Kod kiritilmadi"}, status=status.HTTP_400_BAD_REQUEST)

        if user.verification_code == code and user.code_expire > timezone.now():
            user.is_verified = True
            user.save()
            return Response({"success": "Kod tasdiqlandi"}, status=status.HTTP_200_OK)

        return Response({"error": "Kod noto‘g‘ri yoki eskirgan"}, status=status.HTTP_400_BAD_REQUEST)

    def check_verify(self, user):
        return user.is_verified


class GetNewCodeVerify(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        new_code = random.randint(1000, 9999)
        user.verification_code = new_code
        user.code_expire = timezone.now() + timedelta(minutes=5)
        user.save()

        return Response(
            {"message": "Yangi kod yuborildi", "code": new_code}, 
            status=status.HTTP_200_OK
        )

    def check_verification(self, user):
        return user.is_verified


class ChangeInfoUserApi(UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = ChangeInfoUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)


class PhotoDoneApi(UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = PhotoSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
