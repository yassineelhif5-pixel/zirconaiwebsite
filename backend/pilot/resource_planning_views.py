from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from .resource_planning import ResourcePlanningError, list_resource_capacities, set_resource_capacity, resource_load


class PilotOrganizationResourcesView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,organization_id):
        try:return Response(list_resource_capacities(organization_id))
        except ResourcePlanningError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Resource capacities are unavailable."},status=503)


class PilotOrganizationResourceCapacityView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def put(self,request,organization_id,user_id):
        try:return Response(set_resource_capacity(organization_id,user_id,request.data.get("daily_capacity_hours"),request.data.get("effective_from"),request.data.get("effective_to"),request.data.get("notes","")))
        except ResourcePlanningError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Resource capacity could not be saved."},status=503)


class PilotOrganizationResourceLoadView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,organization_id):
        try:return Response(resource_load(organization_id,request.query_params.get("start_date"),request.query_params.get("end_date")))
        except ResourcePlanningError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Resource load is temporarily unavailable."},status=503)
