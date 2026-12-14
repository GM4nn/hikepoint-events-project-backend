from drf_spectacular.utils import extend_schema,OpenApiParameter
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.types import OpenApiTypes
from core.utils import build_guest_template
from django.http import HttpResponse


from services.s3_storage import S3Storage

class FileListView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(tags=["Files"], summary="Listar archivos cargados a S3")
    def get(self, request):
        
        storage = S3Storage()
        files = storage.list_objects()

        return Response(
            {"count": len(files), "files": files},
            status=status.HTTP_200_OK,
        )

class GuestTemplateView(APIView):
    permission_classes = [AllowAny]
    XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    @extend_schema(
        tags=["Files"],
        summary="Descargar plantilla de invitados (?type=csv o xlsx)",
        parameters=[OpenApiParameter("type", str, enum=["csv", "xlsx"])],
        responses={(200, "text/csv"): OpenApiTypes.STR},
    )
    def get(self, request):
        
        content, content_type, extension = build_guest_template(), self.XLSX_TYPE, "xlsx"

        response = HttpResponse(content, content_type=content_type)
        response["Content-Disposition"] = f'attachment; filename="plantilla_invitados.{extension}"'
        return response