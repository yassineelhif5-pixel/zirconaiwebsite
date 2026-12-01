from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from .reporting import ReportingError, platform_overview, organization_reports, project_reports


class PilotReportingOverviewView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:return Response({"metrics":platform_overview()})
        except Exception:return Response({"detail":"Reporting overview is unavailable."},status=503)


class PilotOrganizationReportsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:return Response({"items":organization_reports(request.query_params.get("search","").strip()[:100])})
        except Exception:return Response({"detail":"Organization reports are unavailable."},status=503)


class PilotProjectReportsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:return Response({"items":project_reports(request.query_params.get("organization_id"),request.query_params.get("search","").strip()[:100])})
        except ReportingError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Project reports are unavailable."},status=503)
