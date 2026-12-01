from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID, uuid4

from django.test import SimpleTestCase
from django.urls import resolve
from rest_framework.test import APIRequestFactory, force_authenticate

from authentication.supabase import SupabaseUser
from pilot.licensing import _json, _uuid, LicensingError
from pilot.licensing_views import PilotLicensePlansView, PilotSubscriptionsView, ClientSubscriptionView


class LicensingUnitTests(SimpleTestCase):
    def test_json_decoder_handles_json_text_and_objects(self):
        self.assertEqual(_json('{"max_schedulers":3}'), {"max_schedulers":3})
        self.assertEqual(_json({"trial_days":3}), {"trial_days":3})
        self.assertEqual(_json(None), {})

    def test_uuid_validator_rejects_invalid_input(self):
        with self.assertRaises(LicensingError):
            _uuid("invalid", "organization_id")

    def test_license_routes_are_registered(self):
        self.assertEqual(resolve("/api/pilot/licensing/plans/").url_name, "pilot-license-plans")
        self.assertEqual(resolve("/api/pilot/licensing/subscriptions/").url_name, "pilot-subscriptions")
        self.assertEqual(resolve("/api/client/subscription/").url_name, "client-subscription")

    @patch("authentication.permissions.is_enabled_pilot", return_value=False)
    def test_non_pilot_cannot_read_license_plans(self, is_pilot):
        request=APIRequestFactory().get("/api/pilot/licensing/plans/")
        force_authenticate(request,user=SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"),email="client@example.test"))
        response=PilotLicensePlansView.as_view()(request)
        self.assertEqual(response.status_code,403)

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    @patch("pilot.licensing_views.list_plans", return_value=[{"code":"demo","limits":{"trial_days":3,"max_schedulers":3}}])
    def test_pilot_can_read_plans(self, plans, is_pilot):
        request=APIRequestFactory().get("/api/pilot/licensing/plans/")
        force_authenticate(request,user=SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"),email="pilot@example.test"))
        response=PilotLicensePlansView.as_view()(request)
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data["items"][0]["limits"]["max_schedulers"],3)

    @patch("authentication.permissions.is_enabled_pilot", return_value=True)
    @patch("pilot.licensing_views.assign_subscription", return_value={"id":str(uuid4()),"status":"trialing"})
    def test_pilot_can_assign_demo_subscription(self, assign, is_pilot):
        request=APIRequestFactory().post("/api/pilot/licensing/subscriptions/",{"organization_id":str(uuid4()),"plan_code":"demo"},format="json")
        user=SupabaseUser(id=UUID("11111111-1111-4111-8111-111111111111"),email="pilot@example.test")
        force_authenticate(request,user=user)
        response=PilotSubscriptionsView.as_view()(request)
        self.assertEqual(response.status_code,201)
        assign.assert_called_once()

    @patch("pilot.licensing_views.client_subscription", return_value={"subscription":None})
    def test_client_subscription_requires_authenticated_user(self, subscription):
        request=APIRequestFactory().get("/api/client/subscription/",{"organization_id":str(uuid4())})
        user=SimpleNamespace(id=uuid4(),email="client@example.test",is_authenticated=True)
        force_authenticate(request,user=user)
        response=ClientSubscriptionView.as_view()(request)
        self.assertEqual(response.status_code,200)
        subscription.assert_called_once()
