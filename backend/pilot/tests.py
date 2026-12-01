from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.views import PilotOverviewView


class PilotOverviewAuthorizationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id="11111111-1111-4111-8111-111111111111",
            email="pilot@example.test",
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_is_forbidden(self, is_pilot):
        request = self.factory.get("/api/pilot/overview/")
        force_authenticate(request, user=self.user)
        response = PilotOverviewView.as_view()(request)
        self.assertEqual(response.status_code, 403)
        is_pilot.assert_called_once_with(self.user.id)

    @patch("pilot.views.connection.cursor")
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_enabled_pilot_can_read_overview(self, is_pilot, metrics_cursor):
        metrics_cursor.return_value.__enter__.return_value.fetchone.return_value = (0,)
        request = self.factory.get("/api/pilot/overview/")
        force_authenticate(request, user=self.user)
        response = PilotOverviewView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["scope"], "platform")
        self.assertIn("organizations", response.data["metrics"])
        is_pilot.assert_called_once_with(self.user.id)
