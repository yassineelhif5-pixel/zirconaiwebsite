from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.crm_views import PilotCRMSummaryView, PilotCRMContactsView, PilotCRMOpportunitiesView


class PilotCRMApiTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_read_crm_summary(self, is_pilot):
        request = self.factory.get("/api/pilot/crm/summary/")
        force_authenticate(request, user=self.user)
        response = PilotCRMSummaryView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.crm.crm_summary", return_value={"contacts_total": 3, "opportunities_total": 1})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_read_crm_summary(self, is_pilot, summary):
        request = self.factory.get("/api/pilot/crm/summary/")
        force_authenticate(request, user=self.user)
        response = PilotCRMSummaryView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["contacts_total"], 3)

    @patch("pilot.crm.create_contact", return_value={"id": "contact-1", "first_name": "Ada"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_contact(self, is_pilot, create):
        request = self.factory.post(
            "/api/pilot/crm/contacts/",
            {"organization_id": "22222222-2222-4222-8222-222222222222", "first_name": "Ada"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotCRMContactsView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("pilot.crm.list_contacts", return_value={"items": [], "total": 0, "limit": 25, "offset": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_contacts(self, is_pilot, listing):
        request = self.factory.get("/api/pilot/crm/contacts/?page=1")
        force_authenticate(request, user=self.user)
        response = PilotCRMContactsView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total"], 0)

    @patch("pilot.crm.create_opportunity", return_value={"id": "opp-1", "stage": "qualification"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_opportunity(self, is_pilot, create):
        request = self.factory.post(
            "/api/pilot/crm/opportunities/",
            {"organization_id": "22222222-2222-4222-8222-222222222222", "name": "GED migration"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotCRMOpportunitiesView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create.assert_called_once()

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_invalid_contact_status_is_rejected(self, is_pilot):
        request = self.factory.get("/api/pilot/crm/contacts/?status=deleted")
        force_authenticate(request, user=self.user)
        response = PilotCRMContactsView.as_view()(request)
        self.assertEqual(response.status_code, 400)
