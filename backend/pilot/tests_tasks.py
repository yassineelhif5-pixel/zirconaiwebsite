from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.task_views import PilotTasksView, PilotTasksSummaryView, PilotTaskDetailView
from pilot.tasks import _planning_values, CRMValidationError


class PilotTasksApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"), email="pilot@example.test")


    def test_planning_values_accept_valid_range_and_hours(self):
        values = _planning_values("2026-12-01", "2026-12-10", 35, "12.5", "4")
        self.assertEqual(values[0:3], ("2026-12-01", "2026-12-10", 35))
        self.assertEqual(str(values[3]), "12.5")
        self.assertEqual(str(values[4]), "4")

    def test_planning_values_reject_end_before_start(self):
        with self.assertRaises(CRMValidationError):
            _planning_values("2026-12-10", "2026-12-01", 0, None, None)

    def test_planning_values_reject_progress_over_100(self):
        with self.assertRaises(CRMValidationError):
            _planning_values(None, None, 101, None, None)

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_list_tasks(self, _pilot):
        request = self.factory.get("/api/pilot/tasks/")
        force_authenticate(request, user=self.user)
        response = PilotTasksView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.tasks.list_tasks", return_value={"items": [], "total": 0, "limit": 25, "offset": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_tasks(self, _pilot, listing):
        request = self.factory.get("/api/pilot/tasks/?status=todo")
        force_authenticate(request, user=self.user)
        response = PilotTasksView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        listing.assert_called_once()

    @patch("pilot.tasks.create_task", return_value={"id": "task-id", "title": "Configurer SSO"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_task(self, _pilot, create):
        request = self.factory.post("/api/pilot/tasks/", {
            "organization_id": "22222222-2222-4222-8222-222222222222",
            "project_id": "33333333-3333-4333-8333-333333333333",
            "title": "Configurer SSO",
        }, format="json")
        force_authenticate(request, user=self.user)
        response = PilotTasksView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("pilot.tasks.update_task", return_value={"id": "task-id", "status": "done"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_update_task_status(self, _pilot, update):
        task_id = UUID("44444444-4444-4444-8444-444444444444")
        request = self.factory.patch(f"/api/pilot/tasks/{task_id}/", {"status": "done"}, format="json")
        force_authenticate(request, user=self.user)
        response = PilotTaskDetailView.as_view()(request, task_id=task_id)
        self.assertEqual(response.status_code, 200)
        update.assert_called_once_with(task_id, status="done")
