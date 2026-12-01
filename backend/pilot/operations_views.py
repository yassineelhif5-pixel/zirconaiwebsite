from uuid import UUID

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from .operations import (
    INCIDENT_SEVERITIES, INCIDENT_STATUSES, REQUEST_PRIORITIES,
    REQUEST_STATUSES, REQUEST_TYPES, OperationError, OperationNotFound,
    create_service_request, list_incidents, list_maintenance_plans,
    list_service_requests, operations_summary, update_incident,
    update_service_request,
)


def pagination(request):
    try:
        page=max(1,int(request.query_params.get("page","1")))
        page_size=min(100,max(1,int(request.query_params.get("page_size","25"))))
        return page,page_size
    except ValueError:
        return None,None


class PilotOperationsSummaryView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:return Response(operations_summary())
        except Exception:return Response({"detail":"Operations summary is temporarily unavailable."},status=503)


class PilotServiceRequestsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        status=request.query_params.get("status","").strip()
        priority=request.query_params.get("priority","").strip()
        request_type=request.query_params.get("request_type","").strip()
        if status and status not in REQUEST_STATUSES:return Response({"detail":"Unsupported request status."},status=400)
        if priority and priority not in REQUEST_PRIORITIES:return Response({"detail":"Unsupported priority."},status=400)
        if request_type and request_type not in REQUEST_TYPES:return Response({"detail":"Unsupported request type."},status=400)
        page,size=pagination(request)
        if page is None:return Response({"detail":"page and page_size must be integers."},status=400)
        try:
            result=list_service_requests(search=request.query_params.get("search","").strip()[:100],status=status,priority=priority,request_type=request_type,organization_id=request.query_params.get("organization_id",""),limit=size,offset=(page-1)*size)
            result["page"]=page
            return Response(result)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Service requests are temporarily unavailable."},status=503)
    def post(self,request):
        try:
            result=create_service_request(organization_id=request.data.get("organization_id"),title=request.data.get("title",""),description=request.data.get("description",""),request_type=request.data.get("request_type","service_request"),priority=request.data.get("priority","medium"),requester_id=request.data.get("requester_id"),assigned_to=request.data.get("assigned_to"))
            return Response(result,status=201)
        except OperationNotFound as exc:return Response({"detail":str(exc)},status=404)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Service request could not be created."},status=503)


class PilotServiceRequestDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def patch(self,request,request_id):
        try:
            UUID(str(request_id))
            result=update_service_request(request_id,status=request.data.get("status"),priority=request.data.get("priority"),assigned_to=request.data.get("assigned_to"),title=request.data.get("title"),description=request.data.get("description"))
            return Response(result)
        except ValueError:return Response({"detail":"Invalid service request ID."},status=400)
        except OperationNotFound as exc:return Response({"detail":str(exc)},status=404)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Service request could not be updated."},status=503)


class PilotIncidentsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        status=request.query_params.get("status","").strip()
        severity=request.query_params.get("severity","").strip()
        if status and status not in INCIDENT_STATUSES:return Response({"detail":"Unsupported incident status."},status=400)
        if severity and severity not in INCIDENT_SEVERITIES:return Response({"detail":"Unsupported incident severity."},status=400)
        page,size=pagination(request)
        if page is None:return Response({"detail":"page and page_size must be integers."},status=400)
        try:
            result=list_incidents(search=request.query_params.get("search","").strip()[:100],status=status,severity=severity,organization_id=request.query_params.get("organization_id",""),limit=size,offset=(page-1)*size)
            result["page"]=page
            return Response(result)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Incidents are temporarily unavailable."},status=503)


class PilotIncidentDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def patch(self,request,incident_id):
        try:
            UUID(str(incident_id))
            result=update_incident(incident_id,status=request.data.get("status"),severity=request.data.get("severity"))
            return Response(result)
        except ValueError:return Response({"detail":"Invalid incident ID."},status=400)
        except OperationNotFound as exc:return Response({"detail":str(exc)},status=404)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Incident could not be updated."},status=503)


class PilotMaintenancePlansView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        status=request.query_params.get("status","").strip()
        if status and status not in {"active","paused","completed"}:return Response({"detail":"Unsupported maintenance status."},status=400)
        page,size=pagination(request)
        if page is None:return Response({"detail":"page and page_size must be integers."},status=400)
        try:
            result=list_maintenance_plans(organization_id=request.query_params.get("organization_id",""),status=status,limit=size,offset=(page-1)*size)
            result["page"]=page
            return Response(result)
        except OperationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Maintenance plans are temporarily unavailable."},status=503)
