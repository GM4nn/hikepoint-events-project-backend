from rest_framework import generics
from EventsProject.pagination import DefaultPagination

from .models import Guest
from .serializers import GuestSerializer
from drf_spectacular.utils import extend_schema


@extend_schema(tags=["Invitados"], summary="Listar invitados de un evento")
class GuestListView(generics.ListAPIView):
    serializer_class = GuestSerializer
    pagination_class = DefaultPagination

    def get_queryset(self):
        return Guest.objects.filter(event_id=self.kwargs["event_id"])

@extend_schema(tags=["Invitados"], summary="Detalle de un invitado")
class GuestDetailView(generics.RetrieveAPIView):
    serializer_class = GuestSerializer

    def get_queryset(self):
        return Guest.objects.filter(event_id=self.kwargs["event_id"], )