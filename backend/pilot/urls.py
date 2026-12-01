from django.urls import path

from .views import CurrentUserView, PilotOverviewView
from .organization_views import (
    PilotOrganizationsView,
    PilotOrganizationDetailView,
    PilotOrganizationMembersView,
)

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("pilot/overview/", PilotOverviewView.as_view(), name="pilot-overview"),
    path("pilot/organizations/", PilotOrganizationsView.as_view(), name="pilot-organizations"),
    path("pilot/organizations/<uuid:organization_id>/", PilotOrganizationDetailView.as_view(), name="pilot-organization-detail"),
    path("pilot/organizations/<uuid:organization_id>/members/", PilotOrganizationMembersView.as_view(), name="pilot-organization-members"),
]
