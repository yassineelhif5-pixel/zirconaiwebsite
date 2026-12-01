from uuid import uuid4
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.calendar_service import CalendarError, _org_uuid, update_calendar


class OrganizationCalendarTests(SimpleTestCase):
    def test_calendar_routes_are_registered(self):
        org=uuid4()
        self.assertEqual(resolve(f"/api/pilot/organizations/{org}/calendar/").url_name,"pilot-organization-calendar")
        self.assertEqual(resolve(f"/api/pilot/organizations/{org}/calendar/holidays/").url_name,"pilot-organization-calendar-holidays")

    def test_organization_uuid_validation(self):
        with self.assertRaises(CalendarError):
            _org_uuid("not-a-uuid")

    def test_workdays_must_be_unique_iso_days(self):
        with self.assertRaises(CalendarError):
            update_calendar(str(uuid4()),name="Calendrier",timezone="Europe/Paris",workdays=[1,1,2])

    def test_calendar_timezone_must_be_iana(self):
        with self.assertRaises(CalendarError):
            update_calendar(str(uuid4()),name="Calendrier",timezone="Mars/Olympus",workdays=[1,2,3,4,5])
