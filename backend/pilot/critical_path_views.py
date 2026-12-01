from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from .critical_path import CriticalPathError, project_critical_path


class PilotProjectCriticalPathView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,project_id):
        try:return Response(project_critical_path(project_id))
        except CriticalPathError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Critical path calculation is temporarily unavailable."},status=503)
