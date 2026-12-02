from django.urls import path
from .risk_register_views import PilotProjectRisksView, PilotProjectRiskDetailView

urlpatterns=[
 path("pilot/project-risks/",PilotProjectRisksView.as_view(),name="pilot-project-risks"),
 path("pilot/project-risks/<uuid:item_id>/",PilotProjectRiskDetailView.as_view(),name="pilot-project-risk-detail"),
]
