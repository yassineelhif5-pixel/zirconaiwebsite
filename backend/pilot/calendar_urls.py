from django.urls import path
from .calendar_views import PilotOrganizationCalendarView, PilotOrganizationCalendarHolidaysView, PilotCalendarHolidayDetailView

urlpatterns=[
 path("pilot/organizations/<uuid:organization_id>/calendar/",PilotOrganizationCalendarView.as_view(),name="pilot-organization-calendar"),
 path("pilot/organizations/<uuid:organization_id>/calendar/holidays/",PilotOrganizationCalendarHolidaysView.as_view(),name="pilot-organization-calendar-holidays"),
 path("pilot/calendar-holidays/<uuid:holiday_id>/",PilotCalendarHolidayDetailView.as_view(),name="pilot-calendar-holiday-detail"),
]
