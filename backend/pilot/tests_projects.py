from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.project_views import PilotProjectsSummaryView, PilotProjectsView


class PilotProjectsApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_read_project_summary(self, is_pilot):
        request = self.factory.get("/api/pilot/projects/summary/")
        force_authenticate(request, user=self.user)
        response = PilotProjectsSummaryView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.projects.project_summary", return_value={"projects_total": 2})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_read_project_summary(self, is_pilot, summary):
        request = self.factory.get("/api/pilot/projects/summary/")
        force_authenticate(request, user=self.user)
        response = PilotProjectsSummaryView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["projects_total"], 2)

    @patch("pilot.projects.list_projects", return_value={"items": [], "total": 0, "limit": 25, "offset": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_projects(self, is_pilot, listing):
        request = self.factory.get("/api/pilot/projects/")
        force_authenticate(request, user=self.user)
        response = PilotProjectsView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        listing.assert_called_once()

    @patch("pilot.projects.create_project", return_value={"id": "project-id", "code": "ZAI-001"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_project(self, is_pilot, create):
        request = self.factory.post(
            "/api/pilot/projects/",
            {"organization_id": "22222222-2222-4222-8222-222222222222", "code": "ZAI-001", "name": "Portail client"},
            format="json")
        force_authenticate(request, user=self.user)
        response = PilotProjectsView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_invalid_project_status_is_rejected(self, is_pilot):
        request = self.factory.get("/api/pilot/projects/?status=deleted")
        force_authenticate(request, user=self.user)
        response = PilotProjectsView.as_view()(request)
        self.assertEqual(response.status_code, 400)
