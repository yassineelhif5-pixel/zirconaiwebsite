from django.urls import path

from .views import CurrentUserView, PilotOverviewView
from .organization_views import (
    PilotOrganizationsView, PilotOrganizationDetailView,
    PilotOrganizationMembersView, PilotOrganizationMemberDetailView, PilotOrganizationInviteView,
)
from .project_views import PilotProjectsSummaryView, PilotProjectsView, PilotProjectDetailView
from .task_views import PilotTasksSummaryView, PilotTasksView, PilotTaskDetailView
from .dependency_views import PilotTaskDependenciesView, PilotTaskDependencyDetailView
from .milestone_views import PilotMilestonesView, PilotMilestoneDetailView
from .crm_views import (
    PilotCRMSummaryView, PilotCRMContactsView, PilotCRMContactDetailView,
    PilotCRMOpportunitiesView, PilotCRMOpportunityDetailView,
)
from .client_portal_urls import urlpatterns as client_portal_urlpatterns
from .licensing_urls import urlpatterns as licensing_urlpatterns
from .time_tracking_urls import urlpatterns as time_tracking_urlpatterns
from .critical_path_urls import urlpatterns as critical_path_urlpatterns
from .calendar_urls import urlpatterns as calendar_urlpatterns
from .resource_planning_urls import urlpatterns as resource_planning_urlpatterns
from .reporting_urls import urlpatterns as reporting_urlpatterns
from .notification_urls import urlpatterns as notification_urlpatterns
from .risk_register_urls import urlpatterns as risk_register_urlpatterns
from .operations_views import (
    PilotOperationsSummaryView, PilotServiceRequestsView,
    PilotServiceRequestDetailView, PilotIncidentsView,
    PilotIncidentDetailView, PilotMaintenancePlansView,
)

urlpatterns = [
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("pilot/overview/", PilotOverviewView.as_view(), name="pilot-overview"),
    path("pilot/organizations/", PilotOrganizationsView.as_view(), name="pilot-organizations"),
    path("pilot/organizations/<uuid:organization_id>/", PilotOrganizationDetailView.as_view(), name="pilot-organization-detail"),
    path("pilot/organizations/<uuid:organization_id>/members/", PilotOrganizationMembersView.as_view(), name="pilot-organization-members"),
    path("pilot/organizations/<uuid:organization_id>/invitations/", PilotOrganizationInviteView.as_view(), name="pilot-organization-invitations"),
    path("pilot/organizations/<uuid:organization_id>/members/<uuid:membership_id>/", PilotOrganizationMemberDetailView.as_view(), name="pilot-organization-member-detail"),
    path("pilot/projects/summary/", PilotProjectsSummaryView.as_view(), name="pilot-projects-summary"),
    path("pilot/projects/", PilotProjectsView.as_view(), name="pilot-projects"),
    path("pilot/projects/<uuid:project_id>/", PilotProjectDetailView.as_view(), name="pilot-project-detail"),
    path("pilot/tasks/summary/", PilotTasksSummaryView.as_view(), name="pilot-tasks-summary"),
    path("pilot/tasks/", PilotTasksView.as_view(), name="pilot-tasks"),
    path("pilot/tasks/<uuid:task_id>/", PilotTaskDetailView.as_view(), name="pilot-task-detail"),
    path("pilot/task-dependencies/", PilotTaskDependenciesView.as_view(), name="pilot-task-dependencies"),
    path("pilot/task-dependencies/<uuid:dependency_id>/", PilotTaskDependencyDetailView.as_view(), name="pilot-task-dependency-detail"),
    path("pilot/milestones/", PilotMilestonesView.as_view(), name="pilot-milestones"),
    path("pilot/milestones/<uuid:milestone_id>/", PilotMilestoneDetailView.as_view(), name="pilot-milestone-detail"),
    path("pilot/crm/summary/", PilotCRMSummaryView.as_view(), name="pilot-crm-summary"),
    path("pilot/crm/contacts/", PilotCRMContactsView.as_view(), name="pilot-crm-contacts"),
    path("pilot/crm/contacts/<uuid:contact_id>/", PilotCRMContactDetailView.as_view(), name="pilot-crm-contact-detail"),
    path("pilot/crm/opportunities/", PilotCRMOpportunitiesView.as_view(), name="pilot-crm-opportunities"),
    path("pilot/crm/opportunities/<uuid:opportunity_id>/", PilotCRMOpportunityDetailView.as_view(), name="pilot-crm-opportunity-detail"),
    path("pilot/operations/summary/", PilotOperationsSummaryView.as_view(), name="pilot-operations-summary"),
    path("pilot/service-requests/", PilotServiceRequestsView.as_view(), name="pilot-service-requests"),
    path("pilot/service-requests/<uuid:request_id>/", PilotServiceRequestDetailView.as_view(), name="pilot-service-request-detail"),
    path("pilot/incidents/", PilotIncidentsView.as_view(), name="pilot-incidents"),
    path("pilot/incidents/<uuid:incident_id>/", PilotIncidentDetailView.as_view(), name="pilot-incident-detail"),
    path("pilot/maintenance-plans/", PilotMaintenancePlansView.as_view(), name="pilot-maintenance-plans"),
]

urlpatterns += client_portal_urlpatterns + licensing_urlpatterns + time_tracking_urlpatterns + critical_path_urlpatterns + calendar_urlpatterns + resource_planning_urlpatterns + reporting_urlpatterns + notification_urlpatterns + risk_register_urlpatterns
