from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from . import client_portal as portal


def _fail(exc):
    return Response({"detail":str(exc)},status=400)


class ClientOrganizationsView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response({"items":portal.user_organizations(str(request.user.id))})
        except Exception:return Response({"detail":"Organizations are temporarily unavailable."},status=503)


class ClientOverviewView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response(portal.organization_overview(str(request.user.id),request.query_params.get("organization_id")))
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Portal overview is temporarily unavailable."},status=503)


class ClientProjectsView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response({"items":portal.list_client_projects(str(request.user.id),request.query_params.get("organization_id"))})
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Projects are temporarily unavailable."},status=503)


class ClientProjectDetailView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request,project_id):
        try:return Response(portal.project_detail(str(request.user.id),request.query_params.get("organization_id"),project_id))
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Project details are temporarily unavailable."},status=503)


class ClientProjectCommentsView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,project_id):
        try:
            item=portal.add_project_comment(str(request.user.id),request.data.get("organization_id"),project_id,request.data.get("body"))
            return Response(item,status=201)
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Comment could not be saved."},status=503)



class ClientProjectDeliverablesView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,project_id):
        try:
            item=portal.create_client_deliverable(str(request.user.id),request.data.get("organization_id"),project_id,request.data.get("title"),request.data.get("storage_path"),request.data.get("version","1.0"))
            return Response(item,status=201)
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Deliverable metadata could not be saved."},status=503)



class ClientDeliverableDecisionView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,deliverable_id):
        try:return Response(portal.decide_deliverable(str(request.user.id),request.data.get("organization_id"),deliverable_id,request.data.get("decision")))
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Deliverable decision could not be saved."},status=503)


class ClientServiceRequestsView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        from django.db import connection
        try:
            org=portal._membership(str(request.user.id),portal._uuid(request.query_params.get("organization_id"),"organization_id"))
            with connection.cursor() as cur:
                cur.execute("""SELECT id,reference,title,description,request_type,priority,status,created_at
                               FROM public.service_requests WHERE organization_id=%s AND requester_id=%s
                               ORDER BY created_at DESC LIMIT 100""",[org["id"],str(request.user.id)])
                rows=cur.fetchall()
            return Response({"items":[dict(zip(("id","reference","title","description","type","priority","status","created_at"),r)) for r in rows]})
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Requests are temporarily unavailable."},status=503)
    def post(self,request):
        try:
            item=portal.create_client_request(str(request.user.id),request.data.get("organization_id"),request.data.get("title"),request.data.get("description",""),request.data.get("priority","medium"))
            return Response(item,status=201)
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Request could not be created."},status=503)


class VictorConversationsView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response({"items":portal.victor_conversations(str(request.user.id),request.query_params.get("organization_id"))})
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Victor conversations are unavailable."},status=503)


class VictorConversationDetailView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request,conversation_id):
        try:return Response(portal.victor_history(str(request.user.id),request.query_params.get("organization_id"),conversation_id))
        except portal.PortalError as exc:return _fail(exc)
        except Exception:return Response({"detail":"Victor conversation is unavailable."},status=503)


class VictorChatView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        try:
            result=portal.send_victor_message(str(request.user.id),request.data.get("organization_id"),request.data.get("message"),request.data.get("conversation_id"),request.data.get("project_id"))
            return Response(result,status=201)
        except portal.PortalError as exc:
            status=503 if "pas encore connecté" in str(exc) or "indisponible" in str(exc) else 400
            return Response({"detail":str(exc)},status=status)
        except Exception:return Response({"detail":"Victor could not process this message."},status=503)
