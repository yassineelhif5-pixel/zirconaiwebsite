from django.urls import path
from .client_portal_views import (
    ClientOrganizationsView, ClientOverviewView, ClientProjectsView,
    ClientProjectDetailView, ClientProjectCommentsView, ClientProjectDeliverablesView, ClientDeliverableDecisionView,
    ClientServiceRequestsView, VictorConversationsView, VictorConversationDetailView, VictorChatView,
)

urlpatterns = [
    path("client/organizations/", ClientOrganizationsView.as_view(), name="client-organizations"),
    path("client/overview/", ClientOverviewView.as_view(), name="client-overview"),
    path("client/projects/", ClientProjectsView.as_view(), name="client-projects"),
    path("client/projects/<uuid:project_id>/", ClientProjectDetailView.as_view(), name="client-project-detail"),
    path("client/projects/<uuid:project_id>/comments/", ClientProjectCommentsView.as_view(), name="client-project-comments"),
    path("client/projects/<uuid:project_id>/deliverables/", ClientProjectDeliverablesView.as_view(), name="client-project-deliverables"),
    path("client/deliverables/<uuid:deliverable_id>/decision/", ClientDeliverableDecisionView.as_view(), name="client-deliverable-decision"),
    path("client/service-requests/", ClientServiceRequestsView.as_view(), name="client-service-requests"),
    path("victor/conversations/", VictorConversationsView.as_view(), name="victor-conversations"),
    path("victor/conversations/<uuid:conversation_id>/", VictorConversationDetailView.as_view(), name="victor-conversation-detail"),
    path("victor/chat/", VictorChatView.as_view(), name="victor-chat"),
]
