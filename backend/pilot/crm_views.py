from uuid import UUID

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from . import crm


def _pagination(request):
    try:
        page = max(1, int(request.query_params.get("page", "1")))
        page_size = min(100, max(1, int(request.query_params.get("page_size", "25"))))
        return page, page_size, None
    except (ValueError, TypeError):
        return None, None, Response({"detail": "page and page_size must be integers."}, status=400)


def _error(exc):
    if isinstance(exc, crm.CRMValidationError):
        return Response({"detail": str(exc)}, status=400)
    if isinstance(exc, crm.CRMNotFound):
        return Response({"detail": str(exc)}, status=404)
    if isinstance(exc, crm.CRMConflict):
        return Response({"detail": str(exc)}, status=409)
    return Response({"detail": "CRM service is temporarily unavailable."}, status=503)


class PilotCRMSummaryView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        try:
            return Response(crm.crm_summary())
        except Exception as exc:
            return _error(exc)


class PilotCRMContactsView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        page, size, error = _pagination(request)
        if error:
            return error
        status = request.query_params.get("status", "")
        if status and status not in crm.CONTACT_STATUSES:
            return Response({"detail": "Unsupported contact lifecycle status."}, status=400)
        try:
            result = crm.list_contacts(
                search=request.query_params.get("search", "").strip()[:100],
                lifecycle_status=status,
                organization_id=request.query_params.get("organization_id") or None,
                limit=size,
                offset=(page - 1) * size,
            )
            result["page"] = page
            return Response(result)
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            contact = crm.create_contact(
                organization_id=request.data.get("organization_id"),
                first_name=request.data.get("first_name"),
                last_name=request.data.get("last_name"),
                company_name=request.data.get("company_name"),
                email=request.data.get("email"),
                phone=request.data.get("phone"),
                lifecycle_status=request.data.get("lifecycle_status", "lead"),
                source=request.data.get("source"),
                owner_id=request.data.get("owner_id"),
            )
            return Response(contact, status=201)
        except Exception as exc:
            return _error(exc)


class PilotCRMContactDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, contact_id):
        try:
            return Response(crm.update_contact(contact_id, **request.data))
        except Exception as exc:
            return _error(exc)


class PilotCRMOpportunitiesView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        page, size, error = _pagination(request)
        if error:
            return error
        stage = request.query_params.get("stage", "")
        if stage and stage not in crm.OPPORTUNITY_STAGES:
            return Response({"detail": "Unsupported opportunity stage."}, status=400)
        try:
            result = crm.list_opportunities(
                search=request.query_params.get("search", "").strip()[:100],
                stage=stage,
                organization_id=request.query_params.get("organization_id") or None,
                limit=size,
                offset=(page - 1) * size,
            )
            result["page"] = page
            return Response(result)
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            opportunity = crm.create_opportunity(
                organization_id=request.data.get("organization_id"),
                name=request.data.get("name"),
                contact_id=request.data.get("contact_id"),
                stage=request.data.get("stage", "qualification"),
                amount=request.data.get("amount"),
                currency=request.data.get("currency", "EUR"),
                expected_close_date=request.data.get("expected_close_date"),
                owner_id=request.data.get("owner_id"),
            )
            return Response(opportunity, status=201)
        except Exception as exc:
            return _error(exc)


class PilotCRMOpportunityDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, opportunity_id):
        try:
            return Response(crm.update_opportunity(opportunity_id, **request.data))
        except Exception as exc:
            return _error(exc)
