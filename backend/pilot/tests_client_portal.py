from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from django.test import SimpleTestCase
from django.urls import resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from . import client_portal
from .client_portal_views import ClientOrganizationsView, ClientOverviewView, VictorChatView


class ClientPortalUnitTests(SimpleTestCase):
    def test_uuid_validation_accepts_uuid(self):
        value = uuid4()
        self.assertEqual(client_portal._uuid(value, "organization_id"), str(value))

    def test_uuid_validation_rejects_invalid_value(self):
        with self.assertRaises(client_portal.PortalError):
            client_portal._uuid("not-a-uuid", "organization_id")

    def test_client_routes_are_registered(self):
        self.assertEqual(resolve("/api/client/organizations/").url_name, "client-organizations")
        self.assertEqual(resolve("/api/victor/chat/").url_name, "victor-chat")
        self.assertEqual(resolve("/api/client/notifications/").url_name, "client-notifications")
        self.assertEqual(resolve("/api/client/notifications/read-all/").url_name, "client-notifications-read-all")
        self.assertEqual(resolve("/api/client/projects/"+str(uuid4())+"/deliverables/").url_name, "client-project-deliverables")

    @patch("pilot.client_portal.user_organizations", return_value=[{"id": str(uuid4()), "name": "Tenant"}])
    def test_organizations_endpoint_returns_memberships(self, organizations):
        factory = APIRequestFactory()
        request = factory.get("/api/client/organizations/")
        force_authenticate(request, user=SimpleNamespace(id=uuid4(), email="client@example.test", is_authenticated=True))
        response = ClientOrganizationsView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["items"][0]["name"], "Tenant")
        organizations.assert_called_once()

    @patch("pilot.client_portal.organization_overview", side_effect=client_portal.PortalError("No tenant access."))
    def test_overview_rejects_missing_membership(self, overview):
        factory = APIRequestFactory()
        request = factory.get("/api/client/overview/", {"organization_id": str(uuid4())})
        force_authenticate(request, user=SimpleNamespace(id=uuid4(), email="client@example.test", is_authenticated=True))
        response = ClientOverviewView.as_view()(request)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["detail"], "No tenant access.")

    def test_victor_chat_requires_authentication(self):
        factory = APIRequestFactory()
        request = factory.post("/api/victor/chat/", {"message": "Bonjour"}, format="json")
        response = VictorChatView.as_view()(request)
        self.assertEqual(response.status_code, 401)
