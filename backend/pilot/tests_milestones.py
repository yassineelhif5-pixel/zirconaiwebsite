from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.milestone_views import PilotMilestonesView, PilotMilestoneDetailView


class PilotMilestonesApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"), email="pilot@example.test")

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_list_milestones(self, _pilot):
        request = self.factory.get("/api/pilot/milestones/")
        force_authenticate(request, user=self.user)
        response = PilotMilestonesView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.milestones.list_milestones", return_value={"items": [], "total": 0, "limit": 25, "offset": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_milestones(self, _pilot, listing):
        request = self.factory.get("/api/pilot/milestones/")
        force_authenticate(request, user=self.user)
        response = PilotMilestonesView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        listing.assert_called_once()

    @patch("pilot.milestones.create_milestone", return_value={"id": "milestone-id", "name": "MVP"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_milestone(self, _pilot, create):
        request = self.factory.post("/api/pilot/milestones/", {
            "organization_id": "22222222-2222-4222-8222-222222222222",
            "project_id": "33333333-3333-4333-8333-333333333333",
            "name": "MVP",
        }, format="json")
        force_authenticate(request, user=self.user)
        response = PilotMilestonesView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("pilot.milestones.update_milestone", return_value={"id": "milestone-id", "status": "completed"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_update_milestone(self, _pilot, update):
        milestone_id = UUID("44444444-4444-4444-8444-444444444444")
        request = self.factory.patch(f"/api/pilot/milestones/{milestone_id}/", {"status": "completed"}, format="json")
        force_authenticate(request, user=self.user)
        response = PilotMilestoneDetailView.as_view()(request, milestone_id=milestone_id)
        self.assertEqual(response.status_code, 200)
        update.assert_called_once_with(milestone_id, status="completed")
