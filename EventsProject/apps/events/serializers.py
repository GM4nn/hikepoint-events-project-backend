from rest_framework import serializers
from .models import Event

class EventSerializer(serializers.ModelSerializer):

    total_guests = serializers.SerializerMethodField()
    
    class Meta:
        model = Event
        fields = '__all__'

    def get_total_guests(self, obj) -> int:
        return obj.guest_list.count()