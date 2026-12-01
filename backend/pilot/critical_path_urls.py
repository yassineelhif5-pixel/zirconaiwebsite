from django.urls import path
from .critical_path_views import PilotProjectCriticalPathView

urlpatterns=[
 path("pilot/projects/<uuid:project_id>/critical-path/",PilotProjectCriticalPathView.as_view(),name="pilot-project-critical-path"),
]
