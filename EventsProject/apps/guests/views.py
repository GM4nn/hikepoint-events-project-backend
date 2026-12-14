from sched import Event
from rest_framework import generics
from core.pagination import DefaultPagination
from .serializers import FileUploadSerializer
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from .models import Guest
from .serializers import GuestSerializer
from rest_framework.parsers import MultiPartParser
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView
from services.s3_storage import S3Storage
from core.celery_client import celery_client
from apps.events.repository import EventRepository
import logging
from celery.result import GroupResult
from core.celery_client import celery_client
from core.settings import BATCH

logger = logging.getLogger(__name__)

@extend_schema(tags=["Invitados"], summary="Listar invitados de un evento")
class GuestListView(generics.ListAPIView):
    serializer_class = GuestSerializer
    pagination_class = DefaultPagination
    
    def get_queryset(self):
        return (
            Guest.objects.filter(event_id=self.kwargs["event_id"])
            .prefetch_related("tickets")
            .order_by("-created_at", "id")
        )

@extend_schema(tags=["Invitados"], summary="Detalle de un invitado")
class GuestDetailView(generics.RetrieveAPIView):
    serializer_class = GuestSerializer

    def get_queryset(self):
        return (
            Guest.objects.filter(event_id=self.kwargs["event_id"])
            .prefetch_related("tickets")
            .order_by("-created_at", "id")
        )
        

class GuestFileUploadView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser]
    storage = S3Storage()
    events_repository = EventRepository()

    @extend_schema(
        tags=["Invitados"],
        summary="Carga masiva de invitados",
        request={
            "multipart/form-data": FileUploadSerializer,
        },
        responses={201: dict},
    )
    def post(self, request):
        logger.info("[UPLOAD] Petición recibida")

        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            logger.error("[UPLOAD] Datos inválidos: %s", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        file = serializer.validated_data["file"]
        event_code = serializer.validated_data["event_code"]
        logger.info("[UPLOAD] Archivo=%s (%s bytes) evento=%s",
                    file.name, file.size, event_code)

        if not self.events_repository.find_by_code(event_code):
            logger.error("[UPLOAD] El evento %s no existe", event_code)
            return Response({"error": "El evento no existe"},
                            status=status.HTTP_404_NOT_FOUND)

        try:
            key = self.storage.upload(file)
            logger.info("[UPLOAD] Subido a S3: %s", key)

            task = celery_client.send_task(
                "guests.processing_file", args=[key, event_code]
            )
            logger.info("[UPLOAD] Tarea enviada: %s", task.id)
        except Exception:
            logger.exception("[UPLOAD] Error al subir o encolar %s", file.name)
            return Response({"error": "No se pudo procesar el archivo"},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(
            {"task_id": task.id, "filename": file.name, "status": "PENDING"},
            status=status.HTTP_202_ACCEPTED,
        )