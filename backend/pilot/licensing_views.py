from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser
from .licensing import (
    LicensingError, LicensingConflict, assign_subscription, list_plans,
    list_subscriptions, update_subscription, client_subscription,
)


class PilotLicensePlansView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:return Response({"items":list_plans()})
        except Exception:return Response({"detail":"License plans are unavailable."},status=503)


class PilotSubscriptionsView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request):
        try:
            status=request.query_params.get("status","").strip()
            if status and status not in {"trialing","active","past_due","canceled","expired"}:
                return Response({"detail":"Unsupported subscription status."},status=400)
            return Response({"items":list_subscriptions(request.query_params.get("search","").strip()[:100],status)})
        except Exception:return Response({"detail":"Subscriptions are unavailable."},status=503)
    def post(self,request):
        try:
            result=assign_subscription(request.data.get("organization_id"),request.data.get("plan_code"),str(request.user.id))
            return Response(result,status=201)
        except LicensingConflict as exc:return Response({"detail":str(exc)},status=409)
        except LicensingError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Subscription could not be assigned."},status=503)


class PilotSubscriptionDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def patch(self,request,subscription_id):
        try:return Response(update_subscription(subscription_id,request.data.get("status")))
        except LicensingError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Subscription could not be updated."},status=503)


class ClientSubscriptionView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response(client_subscription(str(request.user.id),request.query_params.get("organization_id")))
        except LicensingError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Subscription details are unavailable."},status=503)
