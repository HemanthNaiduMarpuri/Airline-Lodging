from django.contrib import admin
from .models import User, Review, Otp

admin.site.register(User)
admin.site.register(Review)
admin.site.register(Otp)