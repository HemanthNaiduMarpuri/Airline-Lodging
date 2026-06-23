from django.contrib import admin
from .models import Booking, FlightBooking, HotelBooking

admin.site.register(Booking)
admin.site.register(FlightBooking)
admin.site.register(HotelBooking)
