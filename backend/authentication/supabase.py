from dataclasses import dataclass
from uuid import UUID

import jwt
from django.conf import settings
from jwt import PyJWKClient, PyJWKClientError
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed


@dataclass(frozen=True)
class SupabaseUser:
    id: UUID
    email: str | None = None

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False


class SupabaseJWTAuthentication(BaseAuthentication):
    """Authenticate Supabase user access tokens using the project's public JWKS."""

    keyword = b"bearer"
    _jwks_client = None

    @classmethod
    def _client(cls):
        if cls._jwks_client is None:
            jwks_url = getattr(settings, "SUPABASE_JWKS_URL", "")
            if not jwks_url:
                raise AuthenticationFailed("Supabase JWT verification is not configured.")
            cls._jwks_client = PyJWKClient(jwks_url, cache_jwk_set=True, lifespan=300)
        return cls._jwks_client

    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if not header:
            return None
        if header[0].lower() != self.keyword:
            return None
        if len(header) != 2:
            raise AuthenticationFailed("Invalid authorization header.")

        token = header[1].decode("utf-8", errors="ignore")
        try:
            signing_key = self._client().get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["ES256", "RS256"],
                audience=settings.SUPABASE_JWT_AUDIENCE,
                issuer=settings.SUPABASE_JWT_ISSUER,
                leeway=30,
                options={"require": ["exp", "sub"]},
            )
            if claims.get("role") != "authenticated":
                raise AuthenticationFailed("A signed-in user token is required.")
            if claims.get("is_anonymous") is True:
                raise AuthenticationFailed("Anonymous sessions are not permitted.")
            user_id = UUID(claims["sub"])
        except AuthenticationFailed:
            raise
        except (jwt.PyJWTError, PyJWKClientError, ValueError, KeyError, UnicodeError):
            raise AuthenticationFailed("Invalid or expired Supabase access token.")

        return SupabaseUser(id=user_id, email=claims.get("email")), claims

    def authenticate_header(self, request):
        return "Bearer"
