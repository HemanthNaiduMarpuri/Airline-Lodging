from django.db import models
import uuid6

class Flight(models.Model):
    class GeographicType(models.TextChoices):
        DOMESTIC = 'DOMESTIC', 'Domestic'
        INTERNATIONAL = 'INTERNATIONAL', 'International'
        REGIONAL = 'REGIONAL', 'Regional'

    class OperationalType(models.TextChoices):
        SCHEDULED = 'SCHEDULED', 'Scheduled Commercial'
        CHARTER = 'CHARTER', 'Charter'

    class HaulType(models.TextChoices):
        SHORT = 'SHORT', 'Short-Haul (<3 hrs)'
        MEDIUM = 'MEDIUM', 'Medium-Haul (3-6 hrs)'
        LONG = 'LONG', 'Long-Haul (>6 hrs)'

    class STATUS_CHOICES(models.TextChoices):
        SCHEDULED = 'S', 'Scheduled'
        BOARDING = 'B', 'Boarding'
        ON_TIME = 'OT', 'On Time'
        DELAYED = 'D', 'Delayed'
        IN_AIR = 'A', 'In Air / Active'
        LANDED = 'L', 'Landed'
        ARRIVED = 'AR', 'Arrived'
        CANCELLED = 'C', 'Cancelled'
        DIVERTED = 'DV', 'Diverted'

    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    airline = models.CharField(max_length=128, unique=True, null=False, blank=False)
    flight_number = models.CharField(max_length=128, unique=True)
    geographic_type = models.CharField(max_length=20, choices=GeographicType.choices, default=GeographicType.DOMESTIC)
    operational_type = models.CharField(max_length=20, choices=OperationalType.choices, default=OperationalType.SCHEDULED)
    haul_type = models.CharField(max_length=10, choices=HaulType.choices, default=HaulType.SHORT)
    origin = models.CharField(max_length=128, null=False, blank=False)
    destination = models.CharField(max_length=128, null=False, blank=False)
    departure_at = models.DateTimeField()
    arrival_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES.choices, default=STATUS_CHOICES.SCHEDULED)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_seats = models.PositiveIntegerField(default=0)
    available_seats = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.airline} -> {self.get_status_display()}"
    
class Seat(models.Model):
    class CLASS_TYPE(models.TextChoices):
        ECONOMY = 'Y', 'Economy'
        PREMIUM_ECONOMY = 'W', 'Premium Economy'
        BUSINESS = 'J', 'Business'
        FIRST_CLASS = 'F', 'First Class'

    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    flight_id = models.ForeignKey(Flight, on_delete=models.CASCADE)
    seat_number = models.CharField(max_length=64, null=False, blank=False)
    class_type = models.CharField(max_length=2, choices=CLASS_TYPE.choices, default=CLASS_TYPE.ECONOMY)
    is_available = models.BooleanField(default=True)
    price_modifier = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.seat_number} -> {self.get_class_type_display()}"

class PricePrediction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    flight_id = models.ForeignKey(Flight, on_delete=models.CASCADE)
    predicted_price = models.DecimalField(max_digits=10, decimal_places=2)
    confidence_score = models.FloatField()
    model_version = models.CharField(max_length=128)
    predicted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.predicted_price} -> {self.model_version}"
    




