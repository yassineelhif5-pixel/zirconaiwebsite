from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .notifications import NotificationError, list_notifications, mark_notification_read, mark_all_notifications_read


class ClientNotificationsView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:return Response(list_notifications(str(request.user.id),request.query_params.get("organization_id"),request.query_params.get("limit",50)))
        except NotificationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Notifications are temporarily unavailable."},status=503)


class ClientNotificationReadView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,notification_id):
        try:return Response(mark_notification_read(str(request.user.id),request.data.get("organization_id"),notification_id))
        except NotificationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Notification could not be updated."},status=503)


class ClientNotificationsReadAllView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        try:return Response(mark_all_notifications_read(str(request.user.id),request.data.get("organization_id")))
        except NotificationError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Notifications could not be updated."},status=503)
