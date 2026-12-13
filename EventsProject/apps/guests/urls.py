from django.urls import path

from . import views

app_name = "guests"

urlpatterns = [
    path("events/<uuid:event_id>/guests/", views.GuestListView.as_view(), name="detail"),
    path("events/<uuid:event_id>/guests/<uuid:pk>/", views.GuestDetailView.as_view(), name="detail"),
    path("guests/", views.GuestFileUploadView.as_view(), name="detail"),
]