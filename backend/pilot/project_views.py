from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from . import projects
from . import crm


def _pagination(request):
    try:
        page = max(1, int(request.query_params.get("page", "1")))
        size = min(100, max(1, int(request.query_params.get("page_size", "25"))))
        return page, size, None
    except (ValueError, TypeError):
        return None, None, Response({"detail": "page and page_size must be integers."}, status=400)


def _error(exc):
    if isinstance(exc, crm.CRMValidationError):
        return Response({"detail": str(exc)}, status=400)
    if isinstance(exc, crm.CRMNotFound):
        return Response({"detail": str(exc)}, status=404)
    if isinstance(exc, crm.CRMConflict):
        return Response({"detail": str(exc)}, status=409)
    return Response({"detail": "Project service is temporarily unavailable."}, status=503)


class PilotProjectsSummaryView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        try:
            return Response(projects.project_summary())
        except Exception as exc:
            return _error(exc)


class PilotProjectsView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        page, size, error = _pagination(request)
        if error:
            return error
        status = request.query_params.get("status", "")
        stage = request.query_params.get("lifecycle_stage", "")
        if status and status not in projects.PROJECT_STATUSES:
            return Response({"detail": "Unsupported project status."}, status=400)
        if stage and stage not in projects.PROJECT_STAGES:
            return Response({"detail": "Unsupported project lifecycle stage."}, status=400)
        try:
            result = projects.list_projects(
                search=request.query_params.get("search", "").strip()[:100],
                status=status, lifecycle_stage=stage,
                organization_id=request.query_params.get("organization_id") or None,
                limit=size, offset=(page - 1) * size)
            result["page"] = page
            return Response(result)
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            result = projects.create_project(
                organization_id=request.data.get("organization_id"),
                code=request.data.get("code"), name=request.data.get("name"),
                description=request.data.get("description"),
                lifecycle_stage=request.data.get("lifecycle_stage", "discovery"),
                status=request.data.get("status", "active"),
                created_by=str(request.user.id))
            return Response(result, status=201)
        except Exception as exc:
            return _error(exc)


class PilotProjectDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, project_id):
        try:
            return Response(projects.update_project(project_id, **request.data))
        except Exception as exc:
            return _error(exc)
