from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from django.urls import resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.organization_views import PilotOrganizationInviteView


class PilotOrganizationInvitationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )
        self.org_id = UUID("22222222-2222-4222-8222-222222222222")

    def test_invitation_route_is_registered(self):
        route = resolve(f"/api/pilot/organizations/{self.org_id}/invitations/")
        self.assertEqual(route.url_name, "pilot-organization-invitations")

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    @patch("pilot.organization_views.invite_member", return_value={
        "invited": True, "email": "client@example.test",
        "member": {"id": "membership-id", "role": "client_user"},
    })
    def test_pilot_can_invite_client_by_email(self, invite, is_pilot):
        request = self.factory.post(
            f"/api/pilot/organizations/{self.org_id}/invitations/",
            {"email": "client@example.test", "role": "client_user"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotOrganizationInviteView.as_view()(request, organization_id=self.org_id)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["invited"])
        invite.assert_called_once_with(
            self.org_id, email="client@example.test",
            role="client_user", invited_by=str(self.user.id),
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_invite(self, is_pilot):
        request = self.factory.post(
            f"/api/pilot/organizations/{self.org_id}/invitations/",
            {"email": "client@example.test", "role": "client_user"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotOrganizationInviteView.as_view()(request, organization_id=self.org_id)
        self.assertEqual(response.status_code, 403)

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    @patch("pilot.organization_views.invite_member", side_effect=__import__("pilot.organizations", fromlist=["InvalidOrganization"]).InvalidOrganization("Email invitations are not configured."))
    def test_missing_invitation_configuration_is_reported(self, invite, is_pilot):
        request = self.factory.post(
            f"/api/pilot/organizations/{self.org_id}/invitations/",
            {"email": "client@example.test", "role": "client_user"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotOrganizationInviteView.as_view()(request, organization_id=self.org_id)
        self.assertEqual(response.status_code, 400)
        self.assertIn("not configured", response.data["detail"].lower())
