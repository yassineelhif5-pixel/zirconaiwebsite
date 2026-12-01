from django.urls import path

from .views import CurrentUserView, PilotOverviewView
from .organization_views import (
    PilotOrganizationsView,
    PilotOrganizationDetailView,
    PilotOrganizationMembersView,
)
from .crm_views import (
    PilotCRMSummaryView,
    PilotCRMContactsView,
    PilotCRMContactDetailView,
    PilotCRMOpportunitiesView,
    PilotCRMOpportunityDetailView,
)

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("pilot/overview/", PilotOverviewView.as_view(), name="pilot-overview"),
    path("pilot/organizations/", PilotOrganizationsView.as_view(), name="pilot-organizations"),
    path("pilot/organizations/<uuid:organization_id>/", PilotOrganizationDetailView.as_view(), name="pilot-organization-detail"),
    path("pilot/organizations/<uuid:organization_id>/members/", PilotOrganizationMembersView.as_view(), name="pilot-organization-members"),
    path("pilot/crm/summary/", PilotCRMSummaryView.as_view(), name="pilot-crm-summary"),
    path("pilot/crm/contacts/", PilotCRMContactsView.as_view(), name="pilot-crm-contacts"),
    path("pilot/crm/contacts/<uuid:contact_id>/", PilotCRMContactDetailView.as_view(), name="pilot-crm-contact-detail"),
    path("pilot/crm/opportunities/", PilotCRMOpportunitiesView.as_view(), name="pilot-crm-opportunities"),
    path("pilot/crm/opportunities/<uuid:opportunity_id>/", PilotCRMOpportunityDetailView.as_view(), name="pilot-crm-opportunity-detail"),
]
