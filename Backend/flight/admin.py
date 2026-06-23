from django.contrib import admin
from .models import Flight, Seat, PricePrediction

admin.site.register(Flight)
admin.site.register(Seat)
admin.site.register(PricePrediction)
