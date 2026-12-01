from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from . import dependencies
from .project_views import _error


class PilotTaskDependenciesView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def get(self, request):
        try:
            project_id = request.query_params.get("project_id")
            if not project_id:
                return Response({"detail": "project_id is required."}, status=400)
            return Response(dependencies.list_task_dependencies(project_id=project_id))
        except Exception as exc:
            return _error(exc)

    def post(self, request):
        try:
            result = dependencies.create_task_dependency(
                project_id=request.data.get("project_id"),
                predecessor_task_id=request.data.get("predecessor_task_id"),
                successor_task_id=request.data.get("successor_task_id"),
                dependency_type=request.data.get("dependency_type", "FS"),
                lag_days=request.data.get("lag_days", 0),
            )
            return Response(result, status=201)
        except Exception as exc:
            return _error(exc)


class PilotTaskDependencyDetailView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    def delete(self, request, dependency_id):
        try:
            return Response(dependencies.delete_task_dependency(dependency_id))
        except Exception as exc:
            return _error(exc)
