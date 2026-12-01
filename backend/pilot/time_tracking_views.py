from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from . import time_tracking


def _error(exc):
    if isinstance(exc,time_tracking.TimeTrackingError):return Response({"detail":str(exc)},status=400)
    return Response({"detail":"Time tracking service is temporarily unavailable."},status=503)


class PilotProjectTimeEntriesView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,project_id):
        try:return Response({"items":time_tracking.list_time_entries(project_id)})
        except Exception as exc:return _error(exc)
    def post(self,request,project_id):
        try:
            item=time_tracking.create_time_entry(
                organization_id=request.data.get("organization_id"),project_id=project_id,
                task_id=request.data.get("task_id"),user_id=request.data.get("user_id"),
                entry_date=request.data.get("entry_date"),hours=request.data.get("hours"),
                description=request.data.get("description",""),billable=request.data.get("billable",True),
                hourly_rate=request.data.get("hourly_rate"))
            return Response(item,status=201)
        except Exception as exc:return _error(exc)


class PilotTimeEntryDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def patch(self,request,entry_id):
        try:return Response(time_tracking.update_time_entry(entry_id,**request.data))
        except Exception as exc:return _error(exc)
    def delete(self,request,entry_id):
        try:return Response(time_tracking.delete_time_entry(entry_id))
        except Exception as exc:return _error(exc)


class PilotProjectFinancialsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,project_id):
        try:return Response(time_tracking.project_financials(project_id))
        except Exception as exc:return _error(exc)
    def put(self,request,project_id):
        try:
            budget=time_tracking.set_project_budget(project_id=project_id,planned_amount=request.data.get("planned_amount"),
                    notes=request.data.get("notes",""),updated_by=str(request.user.id))
            return Response(budget)
        except Exception as exc:return _error(exc)
