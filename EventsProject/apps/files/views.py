from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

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
