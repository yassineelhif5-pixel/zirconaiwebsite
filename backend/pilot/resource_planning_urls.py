from django.urls import path
from .resource_planning_views import PilotOrganizationResourcesView, PilotOrganizationResourceCapacityView, PilotOrganizationResourceLoadView

urlpatterns=[
 path("pilot/organizations/<uuid:organization_id>/resources/",PilotOrganizationResourcesView.as_view(),name="pilot-organization-resources"),
 path("pilot/organizations/<uuid:organization_id>/resources/<uuid:user_id>/capacity/",PilotOrganizationResourceCapacityView.as_view(),name="pilot-organization-resource-capacity"),
 path("pilot/organizations/<uuid:organization_id>/resource-load/",PilotOrganizationResourceLoadView.as_view(),name="pilot-organization-resource-load"),
]
