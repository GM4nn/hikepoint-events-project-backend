import csv
import io

from rest_framework import serializers
from django.core.validators import FileExtensionValidator
from .models import Guest, GuestTicket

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

        try:
            text = value.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise serializers.ValidationError("El archivo está dañado o no está en UTF-8.")
        finally:
            value.seek(0)  # se vuelve al inicio para poder subirlo a S3

        headers = next(csv.reader(io.StringIO(text)), [])
        missing = [name for name in REQUIRED_HEADERS if name not in headers]
        if missing:
            raise serializers.ValidationError(f"Faltan encabezados: {', '.join(missing)}")
        return value