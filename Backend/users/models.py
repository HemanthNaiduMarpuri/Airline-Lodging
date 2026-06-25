from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin
import uuid6
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email=email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email=email, password=password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    email = models.EmailField(unique=True, null=False, blank=False)
    first_name = models.CharField(max_length=50, null=False, blank=False)
    last_name = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=12, blank=False, null=False, unique=True)
    loyalty_points = models.IntegerField(default=0)
    is_google_auth = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name} -> {self.email}'
    
class Review(models.Model):
    class CONTENT_TYPE(models.TextChoices):
        FLIGHT = 'Flight', 'Flight'
        HOTEL = 'Hotel', 'Hotel'
        COMBO_PACK = 'Combo Pack', 'Combo Pack'

    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    user_id = models.ForeignKey(User, on_delete=models.SET_NULL, name='user_review', null=True)
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE.choices, default=CONTENT_TYPE.FLIGHT)
    object_id = models.UUIDField()
    rating = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(100)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.content_type} -> {self.rating}"

class Otp(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=255)
    limit = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def set_otp(self, received_otp):
        self.otp = make_password(received_otp)

    def is_valid(self):
        return (timezone.now() - self.created_at).total_seconds() < 300
    
    def verify_otp(self, received_otp):
        if not received_otp:
            return False
        return check_password(received_otp, self.otp)
    
    def __str__(self):
        return f"{self.otp} -> {self.limit}"
