from unittest.mock import patch
from uuid import UUID

from django.test import SimpleTestCase, override_settings
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory

from authentication.supabase import SupabaseJWTAuthentication


@override_settings(
    SUPABASE_JWKS_URL="https://unygwjayhkutkuciethp.supabase.co/auth/v1/.well-known/jwks.json",
    SUPABASE_JWT_ISSUER="https://unygwjayhkutkuciethp.supabase.co/auth/v1",
    SUPABASE_JWT_AUDIENCE="authenticated",
    DEBUG=True,
)
class SupabaseJWTAuthenticationTests(SimpleTestCase):
    def setUp(self):
        SupabaseJWTAuthentication._jwks_client = None
        self.factory = APIRequestFactory()
        self.auth = SupabaseJWTAuthentication()

    def test_missing_header_returns_none(self):
        self.assertIsNone(self.auth.authenticate(self.factory.get("/api/me/")))

    def test_non_bearer_header_is_not_claimed(self):
        request = self.factory.get("/api/me/", HTTP_AUTHORIZATION="Basic abc")
        self.assertIsNone(self.auth.authenticate(request))

    @patch("authentication.supabase.jwt.decode")
    @patch("authentication.supabase.PyJWKClient")
    def test_valid_signed_in_user_claims_are_mapped(self, jwks_client, decode):
        jwks_client.return_value.get_signing_key_from_jwt.return_value.key = object()
        decode.return_value = {
            "sub": "11111111-1111-4111-8111-111111111111",
            "email": "user@example.test",
            "role": "authenticated",
        }
        request = self.factory.get("/api/me/", HTTP_AUTHORIZATION="Bearer valid.token.value")
        user, claims = self.auth.authenticate(request)
        self.assertEqual(user.id, UUID("11111111-1111-4111-8111-111111111111"))
        self.assertEqual(user.email, "user@example.test")
        self.assertEqual(claims["role"], "authenticated")

    @patch("authentication.supabase.jwt.decode")
    @patch("authentication.supabase.PyJWKClient")
    def test_anonymous_role_is_rejected(self, jwks_client, decode):
        jwks_client.return_value.get_signing_key_from_jwt.return_value.key = object()
        decode.return_value = {"sub": "11111111-1111-4111-8111-111111111111", "role": "anon"}
        request = self.factory.get("/api/me/", HTTP_AUTHORIZATION="Bearer valid.token.value")
        with self.assertRaises(AuthenticationFailed):
            self.auth.authenticate(request)

    @patch("authentication.supabase.connection")
    @patch("authentication.supabase.jwt.decode")
    @patch("authentication.supabase.PyJWKClient")
    def test_postgres_auth_sets_rls_role_and_verified_claims(self, jwks_client, decode, db):
        from contextlib import nullcontext

        db.vendor = "postgresql"
        db.in_atomic_block = True
        cursor = db.cursor.return_value.__enter__.return_value
        decode.return_value = {
            "sub": "11111111-1111-4111-8111-111111111111",
            "email": "user@example.test",
            "role": "authenticated",
            "aud": "authenticated",
            "iss": "https://unygwjayhkutkuciethp.supabase.co/auth/v1",
        }
        request = self.factory.get("/api/me/", HTTP_AUTHORIZATION="Bearer valid.token.value")

        user, claims = self.auth.authenticate(request)

        self.assertEqual(str(user.id), claims["sub"])
        cursor.execute.assert_any_call("SET LOCAL ROLE zirconai_backend")
        cursor.execute.assert_any_call("SET LOCAL row_security = on")
        claim_call = cursor.execute.call_args_list[-1]
        self.assertIn("set_config('request.jwt.claim.sub'", claim_call.args[0])
        self.assertEqual(claim_call.args[1][0], claims["sub"])

    @patch("authentication.supabase.connection")
    @patch("authentication.supabase.jwt.decode")
    @patch("authentication.supabase.PyJWKClient")
    def test_postgres_auth_rejects_missing_atomic_request(self, jwks_client, decode, db):
        db.vendor = "postgresql"
        db.in_atomic_block = False
        decode.return_value = {
            "sub": "11111111-1111-4111-8111-111111111111",
            "role": "authenticated",
        }
        request = self.factory.get("/api/me/", HTTP_AUTHORIZATION="Bearer valid.token.value")
        with self.assertRaises(AuthenticationFailed):
            self.auth.authenticate(request)
