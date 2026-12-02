from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from .risk_register import RiskRegisterError, list_project_risks, create_project_risk, update_project_risk, delete_project_risk


class PilotProjectRisksView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        project_id=request.query_params.get("project_id")
        if not project_id:return Response({"detail":"project_id is required."},status=400)
        try:return Response({"items":list_project_risks(project_id,request.query_params.get("item_type",""))})
        except RiskRegisterError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Risk register is temporarily unavailable."},status=503)

    def post(self,request):
        try:
            result=create_project_risk(
                organization_id=request.data.get("organization_id"),project_id=request.data.get("project_id"),
                item_type=request.data.get("item_type"),title=request.data.get("title"),
                description=request.data.get("description",""),probability=request.data.get("probability",3),
                impact=request.data.get("impact",3),status=request.data.get("status","open"),
                mitigation_plan=request.data.get("mitigation_plan",""),owner_id=request.data.get("owner_id") or None,
                due_date=request.data.get("due_date") or None,created_by=str(request.user.id))
            return Response(result,status=201)
        except RiskRegisterError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Risk or issue could not be created."},status=503)


class PilotProjectRiskDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def patch(self,request,item_id):
        try:return Response(update_project_risk(item_id,**request.data))
        except RiskRegisterError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Risk or issue could not be updated."},status=503)

    def delete(self,request,item_id):
        try:return Response(delete_project_risk(item_id))
        except RiskRegisterError as exc:return Response({"detail":str(exc)},status=404)
        except Exception:return Response({"detail":"Risk or issue could not be deleted."},status=503)
