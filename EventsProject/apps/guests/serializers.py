from rest_framework import serializers
from django.core.validators import FileExtensionValidator
from .models import Guest

class GuestSerializer(serializers.ModelSerializer):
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
            raise serializers.ValidationError("File is empty.")
        return value