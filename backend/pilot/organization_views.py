from uuid import UUID

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from .organizations import (
    ALLOWED_STATUSES,
    OrganizationConflict,
    OrganizationNotFound,
    InvalidOrganization,
    add_member,
    invite_member,
    create_organization,
    list_members,
    update_member,
    remove_member,
    list_organizations,
    update_organization,
)


class PilotOrganizationsView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        search = request.query_params.get("search", "").strip()[:100]
        status = request.query_params.get("status", "").strip()
        if status and status not in ALLOWED_STATUSES:
            return Response({"detail": "Unsupported organization status."}, status=400)
        try:
            page = max(1, int(request.query_params.get("page", "1")))
            page_size = min(100, max(1, int(request.query_params.get("page_size", "25"))))
        except ValueError:
            return Response({"detail": "page and page_size must be integers."}, status=400)
        try:
            result = list_organizations(
                search=search,
                status=status,
                limit=page_size,
                offset=(page - 1) * page_size,
            )
        except Exception:
            return Response({"detail": "Organizations are temporarily unavailable."}, status=503)
        result["page"] = page
        return Response(result)

    def post(self, request):
        name = request.data.get("name", "")
        slug = request.data.get("slug", "")
        owner_user_id = request.data.get("owner_user_id") or None
        if not isinstance(name, str) or not isinstance(slug, str):
            return Response({"detail": "name and slug must be strings."}, status=400)
        try:
            organization = create_organization(
                name=name,
                slug=slug,
                owner_user_id=owner_user_id,
            )
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationConflict as exc:
            return Response({"detail": str(exc)}, status=409)
        except Exception:
            return Response({"detail": "Organization could not be created."}, status=503)
        return Response(organization, status=201)


class PilotOrganizationDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, organization_id):
        try:
            UUID(str(organization_id))
        except ValueError:
            return Response({"detail": "Invalid organization ID."}, status=400)
        name = request.data.get("name")
        status = request.data.get("status")
        if name is not None and not isinstance(name, str):
            return Response({"detail": "name must be a string."}, status=400)
        try:
            organization = update_organization(
                organization_id,
                name=name,
                status=status,
            )
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except Exception:
            return Response({"detail": "Organization could not be updated."}, status=503)
        return Response(organization)


class PilotOrganizationMembersView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request, organization_id):
        try:
            UUID(str(organization_id))
            members = list_members(organization_id)
        except ValueError:
            return Response({"detail": "Invalid organization ID."}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except Exception:
            return Response({"detail": "Organization members are temporarily unavailable."}, status=503)
        return Response({"items": members, "total": len(members)})

    def post(self, request, organization_id):
        try:
            UUID(str(organization_id))
        except ValueError:
            return Response({"detail": "Invalid organization ID."}, status=400)
        user_id = request.data.get("user_id")
        role = request.data.get("role")
        try:
            member = add_member(organization_id, user_id=user_id, role=role)
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except OrganizationConflict as exc:
            return Response({"detail": str(exc)}, status=409)
        except Exception:
            return Response({"detail": "Organization member could not be added."}, status=503)
        return Response(member, status=201)


class PilotOrganizationMemberDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, organization_id, membership_id):
        try:
            UUID(str(organization_id)); UUID(str(membership_id))
            member = update_member(organization_id, membership_id, role=request.data.get("role"))
        except ValueError:
            return Response({"detail": "Invalid organization or membership ID."}, status=400)
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except Exception:
            return Response({"detail": "Organization member could not be updated."}, status=503)
        return Response(member)

    def delete(self, request, organization_id, membership_id):
        try:
            UUID(str(organization_id)); UUID(str(membership_id))
            result = remove_member(organization_id, membership_id)
        except ValueError:
            return Response({"detail": "Invalid organization or membership ID."}, status=400)
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except Exception:
            return Response({"detail": "Organization member could not be removed."}, status=503)
        return Response(result)


class PilotOrganizationInviteView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def post(self, request, organization_id):
        try:
            UUID(str(organization_id))
        except ValueError:
            return Response({"detail": "Invalid organization ID."}, status=400)
        email = request.data.get("email")
        role = request.data.get("role")
        try:
            result = invite_member(organization_id, email=email, role=role, invited_by=str(request.user.id))
        except InvalidOrganization as exc:
            return Response({"detail": str(exc)}, status=400)
        except OrganizationNotFound as exc:
            return Response({"detail": str(exc)}, status=404)
        except OrganizationConflict as exc:
            return Response({"detail": str(exc)}, status=409)
        except Exception:
            return Response({"detail": "The invitation could not be processed."}, status=503)
        return Response(result, status=201 if result.get("invited") else 200)
