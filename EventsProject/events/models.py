import uuid

from django.core.validators import MinValueValidator
from django.db import models
from EventsProject.utils import generate_event_code

class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    name = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, null=True, blank=True)
    type = models.CharField(max_length=20)
    status = models.CharField(max_length=20)
    start_date = models.DateField()
    start_time = models.TimeField()
    end_date = models.DateField()
    end_time = models.TimeField()
    venue = models.CharField(max_length=255)
    city = models.CharField(max_length=120)
    guests = models.PositiveIntegerField(null=True, blank=True)
    initial_budget = models.DecimalField(
        max_digits=24, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0)],
    )
    dress_code = models.CharField(max_length=120)
    confirmation_deadline = models.DateField(null=True, blank=True)
    accent_color = models.CharField(max_length=7)
    cover_image = models.CharField(max_length=500)
    client_id = models.UUIDField(null=True, blank=True)
    studio_id = models.UUIDField()
    event_code = models.CharField(
        max_length=8, unique=True, default=generate_event_code, editable=False
    )

    class Meta:
        managed = False
        db_table = "event"

    def __str__(self):
        return self.name