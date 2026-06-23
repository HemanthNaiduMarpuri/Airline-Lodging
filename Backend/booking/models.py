from django.db import models
import uuid6
from users.models import User
from flight.models import Flight, Seat
from hotel.models import Room

class Booking(models.Model):
    class BOOKING_TYPE(models.TextChoices):
        FLIGHT = 'Flight', 'Flight'
        HOTEL = 'Hotel', 'Hotel'
        COMBO_PACK = 'Combo Pack', 'Combo Pack'

    class STATUS_CHOICES(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        CONFIRMED = 'Confirmed', 'Confirmed'
        COMPLETED = 'Completed', 'Completed'
        CANCELLED = 'Cancelled', 'Cancelled'

    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    user_id = models.ForeignKey(User, on_delete=models.CASCADE, name='user_bookings')
    booking_type = models.CharField(max_length=15, choices=BOOKING_TYPE.choices, default=BOOKING_TYPE.FLIGHT)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES.choices, default=STATUS_CHOICES.PENDING)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    booked_at = models.DateTimeField(auto_now_add=True)
    pnr_code = models.CharField(max_length=6, unique=True, null=False, blank=True)

    def __str__(self):
        return f"{self.booking_type} -> {self.pnr_code}"
    
class FlightBooking(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    booking_id = models.ForeignKey(Booking, on_delete=models.CASCADE, name='bookings')
    flight_id = models.ForeignKey(Flight, on_delete=models.CASCADE, name='flight_booking')
    seat_id = models.ForeignKey(Seat, on_delete=models.CASCADE, name='flight_seat')
    passenger_name = models.CharField(max_length=50, null=False, blank=False)
    passport_number = models.CharField(max_length=20, null=True, blank=True)
    identity_number = models.CharField(max_length=30, null=True, blank=True) # for domestic flights 
    dob = models.DateField()

    def __str__(self):
        return f"{self.passenger_name}"
    
class HotelBooking(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    booking_id = models.ForeignKey(Booking, on_delete=models.CASCADE, name='bookings')
    room_id = models.ForeignKey(Room, on_delete=models.CASCADE, name='room_booking')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.check_in} -> {self.check_out}"


