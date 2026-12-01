from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.dependency_views import PilotTaskDependenciesView, PilotTaskDependencyDetailView


class PilotTaskDependencyApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"), email="pilot@example.test")

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_list_dependencies(self, _pilot):
        request = self.factory.get("/api/pilot/task-dependencies/?project_id=33333333-3333-4333-8333-333333333333")
        force_authenticate(request, user=self.user)
        response = PilotTaskDependenciesView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.dependencies.list_task_dependencies", return_value={"items": [], "total": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_dependencies(self, _pilot, listing):
        request = self.factory.get("/api/pilot/task-dependencies/?project_id=33333333-3333-4333-8333-333333333333")
        force_authenticate(request, user=self.user)
        response = PilotTaskDependenciesView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        listing.assert_called_once()

    @patch("pilot.dependencies.create_task_dependency", return_value={"id": "dep-id"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_dependency(self, _pilot, create):
        request = self.factory.post("/api/pilot/task-dependencies/", {
            "project_id": "33333333-3333-4333-8333-333333333333",
            "predecessor_task_id": "44444444-4444-4444-8444-444444444444",
            "successor_task_id": "55555555-5555-4555-8555-555555555555",
        }, format="json")
        force_authenticate(request, user=self.user)
        response = PilotTaskDependenciesView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("pilot.dependencies.delete_task_dependency", return_value={"id": "dep-id", "deleted": True})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_delete_dependency(self, _pilot, delete):
        dependency_id = UUID("66666666-6666-4666-8666-666666666666")
        request = self.factory.delete(f"/api/pilot/task-dependencies/{dependency_id}/")
        force_authenticate(request, user=self.user)
        response = PilotTaskDependencyDetailView.as_view()(request, dependency_id=dependency_id)
        self.assertEqual(response.status_code, 200)
        delete.assert_called_once_with(dependency_id)
