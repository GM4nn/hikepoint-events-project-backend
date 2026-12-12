from django.db import models
from django.core.validators import MinValueValidator
from EventsProject.utils import generate_code
from events.models import Event
import uuid

# Create your models here.

class Guest(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)
    guest_name = models.CharField()
    label = models.CharField(null=True, blank=True)
    is_graduate = models.BooleanField(null=True, blank=True)
    party_size = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    code = models.CharField(unique=True, default=generate_code, editable=False)
    rsvp_status = models.CharField(default="PENDING")
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="guest_list"
    )

    class Meta:
        managed = False
        db_table = "guest"

    def __str__(self):
        return self.guest_name


class GuestTicket(models.Model):
    ticket_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)
    ticket_status = models.CharField(default="PENDING")
    number_of_seats = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    guest = models.ForeignKey(
        Guest, on_delete=models.CASCADE, related_name="tickets"
    )
    ticket_type_id = models.UUIDField(null=True, blank=True)
    ticket_code = models.CharField(unique=True, default=generate_code, editable=False)
    sale_price = models.DecimalField(
        max_digits=20, decimal_places=2, null=True, blank=True
    )

    class Meta:
        managed = False
        db_table = "guest_tickets"

    def __str__(self):
        return self.ticket_code
