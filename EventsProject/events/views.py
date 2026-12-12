from rest_framework import generics

# Create your views here.
from .models import Event
from .serializers import EventSerializer
from drf_spectacular.utils import extend_schema
from EventsProject.pagination import DefaultPagination


@extend_schema(tags=["Eventos"], summary="Listar eventos")
class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    pagination_class = DefaultPagination

@extend_schema(tags=["Eventos"], summary="Detalle de un evento")
class EventDetailView(generics.RetrieveAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer