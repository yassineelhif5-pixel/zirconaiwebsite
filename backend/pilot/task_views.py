from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from . import crm, tasks
from .project_views import _pagination, _error


class PilotTasksSummaryView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        try:
            return Response(tasks.task_summary(
                organization_id=request.query_params.get("organization_id") or None,
                project_id=request.query_params.get("project_id") or None))
        except Exception as exc:
            return _error(exc)


class PilotTasksView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        page, size, error = _pagination(request)
        if error: return error
        try:
            result = tasks.list_tasks(
                organization_id=request.query_params.get("organization_id") or None,
                project_id=request.query_params.get("project_id") or None,
                status=request.query_params.get("status", ""),
                priority=request.query_params.get("priority", ""),
                assigned_to=request.query_params.get("assigned_to") or None,
                search=request.query_params.get("search", "").strip()[:100],
                limit=size, offset=(page - 1) * size)
            result["page"] = page
            return Response(result)
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            result = tasks.create_task(
                organization_id=request.data.get("organization_id"),
                project_id=request.data.get("project_id"),
                title=request.data.get("title"),
                description=request.data.get("description"),
                milestone_id=request.data.get("milestone_id") or None,
                status=request.data.get("status", "todo"),
                priority=request.data.get("priority", "medium"),
                assigned_to=request.data.get("assigned_to") or None,
                due_at=request.data.get("due_at") or None,
                planned_start_at=request.data.get("planned_start_at"),
                planned_end_at=request.data.get("planned_end_at"),
                progress_percent=request.data.get("progress_percent", 0),
                estimated_hours=request.data.get("estimated_hours"),
                actual_hours=request.data.get("actual_hours"))
            return Response(result, status=201)
        except Exception as exc:
            return _error(exc)


class PilotTaskDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def patch(self, request, task_id):
        try:
            return Response(tasks.update_task(task_id, **request.data))
        except Exception as exc:
            return _error(exc)
