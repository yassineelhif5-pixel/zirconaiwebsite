from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.views import PilotOverviewView
from pilot.organization_views import PilotOrganizationsView, PilotOrganizationDetailView, PilotOrganizationMembersView, PilotOrganizationMemberDetailView


class PilotOverviewAuthorizationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_is_forbidden(self, is_pilot):
        request = self.factory.get("/api/pilot/overview/")
        force_authenticate(request, user=self.user)
        response = PilotOverviewView.as_view()(request)
        self.assertEqual(response.status_code, 403)
        is_pilot.assert_called_once_with(self.user.id)

    @patch("pilot.views.get_platform_metrics", return_value={
        "organizations": 0, "memberships": 0, "projects": 0,
        "crm_contacts": 0, "crm_opportunities": 0, "service_requests": 0,
        "incidents": 0, "ai_agent_runs": 0, "pending_approvals": 0,
    })
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_enabled_pilot_can_read_overview(self, is_pilot, metrics):
        request = self.factory.get("/api/pilot/overview/")
        force_authenticate(request, user=self.user)
        response = PilotOverviewView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["scope"], "platform")
        self.assertEqual(response.data["metrics"]["organizations"], 0)
        is_pilot.assert_called_once_with(self.user.id)
        metrics.assert_called_once_with()


class PilotOrganizationAPITests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_list_organizations(self, is_pilot):
        request = self.factory.get("/api/pilot/organizations/")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationsView.as_view()(request)
        self.assertEqual(response.status_code, 403)

    @patch("pilot.organization_views.list_organizations", return_value={"items": [], "total": 0, "limit": 25, "offset": 0})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_list_organizations(self, is_pilot, list_orgs):
        request = self.factory.get("/api/pilot/organizations/?page=1&page_size=25")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationsView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total"], 0)
        list_orgs.assert_called_once_with(search="", status="", limit=25, offset=0)

    @patch("pilot.organization_views.create_organization", return_value={"id": "org-id", "name": "Acme", "slug": "acme", "status": "active"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_create_organization(self, is_pilot, create_org):
        request = self.factory.post("/api/pilot/organizations/", {"name": "Acme"}, format="json")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationsView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        create_org.assert_called_once_with(name="Acme", slug="", owner_user_id=None)

    @patch("pilot.organization_views.update_organization", return_value={"id": "org-id", "name": "Acme Ltd", "status": "active"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_update_organization_name(self, is_pilot, update_org):
        org_id = UUID("22222222-2222-4222-8222-222222222222")
        request = self.factory.patch(f"/api/pilot/organizations/{org_id}/", {"name": "Acme Ltd"}, format="json")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationDetailView.as_view()(request, organization_id=org_id)
        self.assertEqual(response.status_code, 200)
        update_org.assert_called_once()

    @patch("pilot.organization_views.add_member", return_value={"id": "member-id", "user_id": "33333333-3333-4333-8333-333333333333", "role": "client_user"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_add_existing_auth_user(self, is_pilot, add):
        org_id = UUID("22222222-2222-4222-8222-222222222222")
        request = self.factory.post(
            f"/api/pilot/organizations/{org_id}/members/",
            {"user_id": "33333333-3333-4333-8333-333333333333", "role": "client_user"},
            format="json",
        )
        force_authenticate(request, user=self.user)
        response = PilotOrganizationMembersView.as_view()(request, organization_id=org_id)
        self.assertEqual(response.status_code, 201)
        add.assert_called_once()

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_invalid_organization_status_is_rejected(self, is_pilot):
        org_id = UUID("22222222-2222-4222-8222-222222222222")
        request = self.factory.patch(f"/api/pilot/organizations/{org_id}/", {"status": "deleted"}, format="json")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationDetailView.as_view()(request, organization_id=org_id)
        self.assertEqual(response.status_code, 400)


class PilotOrganizationMemberDetailAPITests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SupabaseUser(
            id=UUID("11111111-1111-4111-8111-111111111111"),
            email="pilot@example.test",
        )
        self.org_id = UUID("22222222-2222-4222-8222-222222222222")
        self.member_id = UUID("33333333-3333-4333-8333-333333333333")

    @patch("pilot.organization_views.update_member", return_value={"id": str(UUID("33333333-3333-4333-8333-333333333333")), "user_id": str(UUID("44444444-4444-4444-8444-444444444444")), "role": "tech_lead"})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_change_member_role(self, is_pilot, update):
        request = self.factory.patch(
            f"/api/pilot/organizations/{self.org_id}/members/{self.member_id}/",
            {"role": "tech_lead"}, format="json"
        )
        force_authenticate(request, user=self.user)
        response = PilotOrganizationMemberDetailView.as_view()(request, organization_id=self.org_id, membership_id=self.member_id)
        self.assertEqual(response.status_code, 200)
        update.assert_called_once_with(self.org_id, self.member_id, role="tech_lead")

    @patch("pilot.organization_views.remove_member", return_value={"id": str(UUID("33333333-3333-4333-8333-333333333333")), "removed": True})
    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    def test_pilot_can_remove_member(self, is_pilot, remove):
        request = self.factory.delete(f"/api/pilot/organizations/{self.org_id}/members/{self.member_id}/")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationMemberDetailView.as_view()(request, organization_id=self.org_id, membership_id=self.member_id)
        self.assertEqual(response.status_code, 200)
        remove.assert_called_once_with(self.org_id, self.member_id)

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_remove_member(self, is_pilot):
        request = self.factory.delete(f"/api/pilot/organizations/{self.org_id}/members/{self.member_id}/")
        force_authenticate(request, user=self.user)
        response = PilotOrganizationMemberDetailView.as_view()(request, organization_id=self.org_id, membership_id=self.member_id)
        self.assertEqual(response.status_code, 403)
