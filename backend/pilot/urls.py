from django.urls import path

from .views import CurrentUserView, PilotOverviewView

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("pilot/overview/", PilotOverviewView.as_view(), name="pilot-overview"),
]
