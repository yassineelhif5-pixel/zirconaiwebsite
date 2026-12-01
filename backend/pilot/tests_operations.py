from uuid import UUID
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.operations_views import PilotOperationsSummaryView, PilotServiceRequestsView, PilotIncidentsView


class PilotOperationsAPITests(SimpleTestCase):
    def setUp(self):
        self.factory=APIRequestFactory()
        self.user=SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"),email="pilot@example.test")

    @patch("authentication.permissions.is_enabled_pilot",return_value=False)
    def test_non_pilot_cannot_read_operations_summary(self,check):
        request=self.factory.get("/api/pilot/operations/summary/")
        force_authenticate(request,user=self.user)
        response=PilotOperationsSummaryView.as_view()(request)
        self.assertEqual(response.status_code,403)

    @patch("pilot.operations_views.operations_summary",return_value={"open_requests":2,"new_requests":1,"open_incidents":1,"critical_incidents":0,"monitored_resources":4,"maintenance_due":1})
    @patch("authentication.permissions.is_enabled_pilot",return_value=True)
    def test_pilot_can_read_operations_summary(self,check,summary):
        request=self.factory.get("/api/pilot/operations/summary/")
        force_authenticate(request,user=self.user)
        response=PilotOperationsSummaryView.as_view()(request)
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data["open_requests"],2)

    @patch("pilot.operations_views.list_service_requests",return_value={"items":[],"total":0,"limit":25,"offset":0})
    @patch("authentication.permissions.is_enabled_pilot",return_value=True)
    def test_pilot_can_list_service_requests(self,check,list_requests):
        request=self.factory.get("/api/pilot/service-requests/")
        force_authenticate(request,user=self.user)
        response=PilotServiceRequestsView.as_view()(request)
        self.assertEqual(response.status_code,200)
        list_requests.assert_called_once()

    @patch("authentication.permissions.is_enabled_pilot",return_value=False)
    def test_non_pilot_cannot_list_incidents(self,check):
        request=self.factory.get("/api/pilot/incidents/")
        force_authenticate(request,user=self.user)
        response=PilotIncidentsView.as_view()(request)
        self.assertEqual(response.status_code,403)

    @patch("pilot.operations_views.list_incidents",return_value={"items":[],"total":0,"limit":25,"offset":0})
    @patch("authentication.permissions.is_enabled_pilot",return_value=True)
    def test_pilot_can_list_incidents(self,check,list_items):
        request=self.factory.get("/api/pilot/incidents/?severity=critical")
        force_authenticate(request,user=self.user)
        response=PilotIncidentsView.as_view()(request)
        self.assertEqual(response.status_code,200)
        list_items.assert_called_once()
