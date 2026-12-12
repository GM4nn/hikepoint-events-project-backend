from rest_framework import generics

# Create your views here.
from rest_framework.pagination import CursorPagination
from .models import Event
from .serializers import EventSerializer

class EventCursorPagination(CursorPagination):
    page_size = 100
    ordering = '-created_at'

class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    pagination_class = EventCursorPagination