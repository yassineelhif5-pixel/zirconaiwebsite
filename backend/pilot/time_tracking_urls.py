from django.urls import path
from .time_tracking_views import PilotProjectTimeEntriesView, PilotTimeEntryDetailView, PilotProjectFinancialsView

urlpatterns=[
 path("pilot/projects/<uuid:project_id>/time-entries/",PilotProjectTimeEntriesView.as_view(),name="pilot-project-time-entries"),
 path("pilot/time-entries/<uuid:entry_id>/",PilotTimeEntryDetailView.as_view(),name="pilot-time-entry-detail"),
 path("pilot/projects/<uuid:project_id>/financials/",PilotProjectFinancialsView.as_view(),name="pilot-project-financials"),
]
