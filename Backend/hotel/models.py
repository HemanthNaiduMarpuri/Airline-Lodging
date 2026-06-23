from django.db import models
import uuid6

class Hotel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    name = models.CharField(max_length=100, null=False, blank=False)
    city = models.CharField(max_length=35, null=False, blank=False)
    address = models.CharField(max_length=100, null=False, blank=False)
    landmark = models.CharField(max_length=50)
    postcode = models.CharField(max_length=10, null=False, blank=False)
    latitude = models.FloatField()
    longitude = models.FloatField()
    star_rating = models.FloatField()
    amenities = models.TextField()
    thumbnail_url = models.ImageField(upload_to='hotel_images/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} -> {self.city}"
    
class Room(models.Model):
    class ROOM_TYPE(models.TextChoices):
        SINGLE = 'SGL', 'Single'
        DOUBLE = 'DBL', 'Double'
        DELUXE = 'DLX', 'Deluxe'
        SUITE = 'STE', 'Suite'
    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    hotel_id = models.ForeignKey(Hotel, on_delete=models.CASCADE)
    room_type = models.CharField(max_length=3, choices=ROOM_TYPE.choices, default=ROOM_TYPE.SINGLE)
    room_number = models.CharField(max_length=10, null=False, blank=False)
    capacity = models.PositiveIntegerField(default=1)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    photos = models.ImageField(upload_to='hotel_room_images/', blank=True, null=True) # need to add list of images feature using cloudniary

    def __str__(self):
        return f"{self.get_room_type_display()} -> {self.price_per_night}"
    
