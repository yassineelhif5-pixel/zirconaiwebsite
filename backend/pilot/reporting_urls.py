from django.urls import path
from .reporting_views import PilotReportingOverviewView, PilotOrganizationReportsView, PilotProjectReportsView

urlpatterns=[
 path("pilot/reports/overview/",PilotReportingOverviewView.as_view(),name="pilot-reporting-overview"),
 path("pilot/reports/organizations/",PilotOrganizationReportsView.as_view(),name="pilot-organization-reports"),
 path("pilot/reports/projects/",PilotProjectReportsView.as_view(),name="pilot-project-reports"),
]
