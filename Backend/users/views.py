import random
from django.contrib.auth import authenticate
from rest_framework import generics, permissions
from rest_framework.views import APIView, Response
from .models import Otp, User
from .serializers import UserSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.utils import timezone
from .serializers import OtpSerializer, PasswordSerializer
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
import requests
from rest_framework import status

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
    
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logged out successfully'})
        except Exception:
            return Response({'error': 'Invalid token'}, status=400)

class ForgotPassword(APIView):
    permission_classes=[AllowAny]
    def post(self, request, *args, **kwargs):
        try:
            email = request.data.get('email')

            has_user = User.objects.get(email=email)
            if not has_user:
                return Response({'message':'No User Found'}, status=404)
            
            if has_user:
                with transaction.atomic():
                    last_otp = (
                                Otp.objects
                                .select_for_update()  
                                .filter(user_id=has_user)
                                .order_by('-created_at')
                                .first()
                            )
                    
                    if last_otp and (timezone.now() - last_otp.created_at).total_seconds() < 30:
                        return Response({'message': 'Wait for 30 seconds before clicking for new otp'}, status=400)
                    
                    Otp.objects.filter(user_id=has_user).delete()

                    otp = f"{random.randint(100000, 999999)}"
                    otp_obj = Otp.objects.create(user_id=has_user)
                    otp_obj.set_otp(otp)
                    otp_obj.save()

                    print(otp)

                    return Response({'message': 'Otp Sent via email'}, status=200)
            return Response({"error": "System Error!"}, status=401)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
            
class RequestOtp(APIView):
    permission_classes=[AllowAny]
    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            serializer = OtpSerializer(data=data)
            if serializer.is_valid():
                email = serializer.validated_data['email']
                password = serializer.validated_data['password']

                if not email or not password:
                    return Response({'message':"Not provided credentials"}, status=403)

                user = authenticate(email=email, password=password)

                if not user:
                    return Response({'message':'No user is found with these credentials'}, status=404)

                if user:
                    with transaction.atomic():
                        last_otp = (Otp.objects.select_for_update().filter(user_id=user).order_by('-created_at').first())   

                        if last_otp and (timezone.now() - last_otp.created_at).total_seconds() < 30:
                            return Response({'message': 'Wait for 30 seconds before clicking for new otp'}, status=400)

                        Otp.objects.filter(user_id=user).delete()

                        received_otp = f"{random.randint(100000, 999999)}" 
                        otp_obj = Otp.objects.create(user_id=user)
                        otp_obj.set_otp(received_otp)   
                        otp_obj.save()

                        print(received_otp)

                        return Response({'message': 'Otp Sent via email'}, status=200)
            return Response({"error": "System Error!"}, status=401)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
class VerifyOtp(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('otp')
        _from = request.data.get('_from')

        if not email or otp is None or not _from:
            return Response({'message':'Not provided required details'}, status=400)
            
        user = User.objects.get(email=email)

        if not user:
            return Response({'message':'No user found'}, status=404)
        
        try:
            with transaction.atomic():
                user_otp = Otp.objects.select_for_update().filter(user_id=user).order_by('-created_at').first()
                
                if not user_otp:
                    return Response({"error": "No OTP found"}, status=400)
                
                if not user_otp.is_valid():
                    user_otp.delete()
                    return Response({"error": "OTP expired"}, status=400)
                
                if user_otp.limit >=5:
                    user_otp.delete()
                    return Response({"error": "Too many attempts"}, status=403)

                if not user_otp.verify_otp(otp):
                    user_otp.limit += 1
                    user_otp.save()
                    return Response({"error": f"Invalid OTP ({user_otp.limit}/5)"}, status=400)

                if _from == 'forgot_password':
                    serializer = PasswordSerializer(data=request.data)

                    if serializer.is_valid():
                        new_password = serializer.validated_data['new_password']

                        validate_password(new_password, user)

                        user.set_password(new_password)
                        user.save()

                    refresh = RefreshToken.for_user(user)
                    user_otp.delete()

                    return Response({'refresh':str(refresh),'access':str(refresh.access_token)}, status=200)
                
                elif _from == 'verify_otp':
                    refresh = RefreshToken.for_user(user)
                    user_otp.delete()

                    return Response({'refresh':str(refresh), 'access':str(refresh.access_token)}, status=200)
                return Response({'message':"Sever error"}, status=500)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
        
class GoogleLogin(APIView):
    def post(self, request):
        access_token = request.data.get('access_token')
        
        if not access_token:
            return Response({"message":"No access token provided"},status=status.HTTP_400_BAD_REQUEST)
        
        google_api_url = f"https://googleapis.com{access_token}"
        response_ = requests.get(google_api_url)

        if response_.status_code != 200:
            return Response({'message':"Invalid google token"}, status=status.HTTP_400_BAD_REQUEST)
        
        user_info = response_.json()
        email = user_info.get('email')
        first_name = user_info.get('given_name', '')
        last_name = user_info.get('family_name', '')

        if not email:
            return Response({'message':"Not email is provided by google"}, status=status.HTTP_400_BAD_REQUEST)
        
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name':first_name,
                'last_name':last_name
            }
        )

        if not created:
            return Response({'message':"User not created, Try again!"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        refresh_token = RefreshToken.for_user(user)

        return Response({
            'refresh': str(refresh_token),
            'access': str(refresh_token.access_token),
            'user': {
                'email': user.email,
                'first_name': user.first_name
            }
        }, status=status.HTTP_200_OK)
