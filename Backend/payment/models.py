from django.db import models
import uuid6
from booking.models import Booking

class Payment(models.Model):
    class PAYMENT_STATUS(models.TextChoices):
        PENDING = 'PENDING', 'Pending Payment'
        PROCESSING = 'PROCESSING', 'Processing'
        SUCCESS = 'SUCCESS', 'Payment Successful'
        FAILED = 'FAILED', 'Payment Failed'
        DECLINED = 'DECLINED', 'Card Declined'
        TIMEOUT = 'TIMEOUT', 'Session Timeout'
        PARTIALLY_REFUNDED = 'PARTIALLY_REFUNDED', 'Partially Refunded'
        REFUNDED = 'REFUNDED', 'Fully Refunded'
        DISPUTED = 'DISPUTED', 'Chargeback / Disputed'

    id = models.UUIDField(primary_key=True, default=uuid6.uuid7, editable=False)
    booking_id = models.ForeignKey(Booking, on_delete=models.CASCADE, name='booking_payment')
    gateway = models.CharField(max_length=20, default='Stripe')
    transaction_id = models.CharField(max_length=250)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices= PAYMENT_STATUS.choices, default=PAYMENT_STATUS.PENDING)
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_id[:25]} -> {self.status}"