from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    SignUpView,
    VerifyCodeApiView,
    GetNewCodeVerify,
    ChangeInfoUserApi,
    UploadPhotoApiView,
)

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path("verify/", VerifyCodeApiView.as_view(), name="verify-code"),
    path("verify/new-code/", GetNewCodeVerify.as_view(), name="get-new-code"),
    path("user/change-info/", ChangeInfoUserApi.as_view(), name="change-info-user"),
    path("user/photo/", UploadPhotoApiView.as_view(), name="upload-photo"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
]
