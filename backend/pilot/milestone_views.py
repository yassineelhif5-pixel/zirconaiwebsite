from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from . import milestones
from .project_views import _pagination, _error


class PilotMilestonesView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        page, size, error = _pagination(request)
        if error:
            return error
        try:
            result = milestones.list_milestones(
                organization_id=request.query_params.get("organization_id") or None,
                project_id=request.query_params.get("project_id") or None,
                status=request.query_params.get("status", ""),
                search=request.query_params.get("search", "").strip()[:100],
                limit=size, offset=(page - 1) * size)
            result["page"] = page
            return Response(result)
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            result = milestones.create_milestone(
                organization_id=request.data.get("organization_id"),
                project_id=request.data.get("project_id"),
                name=request.data.get("name"),
                description=request.data.get("description"),
                due_date=request.data.get("due_date") or None,
                status=request.data.get("status", "planned"))
            return Response(result, status=201)
        except Exception as exc:
            return _error(exc)


class PilotMilestoneDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, milestone_id):
        try:
            return Response(milestones.update_milestone(milestone_id, **request.data))
        except Exception as exc:
            return _error(exc)
