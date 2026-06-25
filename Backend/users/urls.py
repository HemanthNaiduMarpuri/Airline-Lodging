from django.urls import path
from .views import RegisterView, LogoutView, ProfileView, ForgotPassword, RequestOtp, VerifyOtp

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('profile/', ProfileView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('forgot-password/', ForgotPassword.as_view()),
    path('request-otp/', RequestOtp.as_view()),
    path('verify-otp/', VerifyOtp.as_view())
]
