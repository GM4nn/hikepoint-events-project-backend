import csv
import io

from rest_framework import serializers
from django.core.validators import FileExtensionValidator
from .models import Guest, GuestTicket
from core.utils import validate_guest_file


REQUIRED_HEADERS = ["guest_name", "party_size", "code"]


class GuestTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = GuestTicket
        fields = ["ticket_id", "ticket_code", "ticket_status", "number_of_seats", "sale_price"]


class GuestSerializer(serializers.ModelSerializer):
    tickets = GuestTicketSerializer(many=True, read_only=True)

    class Meta:
        model = Guest
        fields = '__all__'


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField(
        validators=[FileExtensionValidator(allowed_extensions=["csv"])]
    )
    event_code = serializers.CharField(max_length=8)

    def validate_file(self, value):
        
        if value.size == 0:
            raise serializers.ValidationError("El archivo está vacío.")

        content = value.read()
        value.seek(0)

        error = validate_guest_file(value.name, content)

        if error:
            raise serializers.ValidationError(error)
            
        return value