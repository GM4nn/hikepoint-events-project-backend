# apps/files/urls.py
from django.urls import path
from .views import FileListView, GuestTemplateView

urlpatterns = [
    path("", FileListView.as_view(), name="file-list"),
    path("template/", GuestTemplateView.as_view(), name="guest-template"),

]
