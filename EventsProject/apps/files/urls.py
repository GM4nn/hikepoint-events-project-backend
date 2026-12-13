# apps/files/urls.py
from django.urls import path
from .views import FileListView

urlpatterns = [
    path("", FileListView.as_view(), name="file-list"),
]
