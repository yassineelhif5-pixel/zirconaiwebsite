from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.permissions import IsPilotUser
from .calendar_service import CalendarError, get_calendar, update_calendar, add_holiday, remove_holiday


class PilotOrganizationCalendarView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def get(self,request,organization_id):
        try:return Response(get_calendar(organization_id))
        except CalendarError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Calendar is temporarily unavailable."},status=503)
    def put(self,request,organization_id):
        try:
            result=update_calendar(organization_id,name=request.data.get("name"),timezone=request.data.get("timezone"),workdays=request.data.get("workdays"))
            return Response(result)
        except CalendarError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Calendar could not be updated."},status=503)


class PilotOrganizationCalendarHolidaysView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def post(self,request,organization_id):
        try:return Response(add_holiday(organization_id,holiday_date=request.data.get("holiday_date"),name=request.data.get("name")),status=201)
        except CalendarError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Holiday could not be added."},status=503)


class PilotCalendarHolidayDetailView(APIView):
    permission_classes=[IsAuthenticated,IsPilotUser]
    def delete(self,request,holiday_id):
        try:return Response(remove_holiday(holiday_id))
        except CalendarError as exc:return Response({"detail":str(exc)},status=400)
        except Exception:return Response({"detail":"Holiday could not be removed."},status=503)
