from datetime import date
from decimal import Decimal
from uuid import uuid4

from django.test import SimpleTestCase
from django.urls import resolve

from pilot.time_tracking import _hours, _rate, _date, TimeTrackingError


class TimeTrackingValidationTests(SimpleTestCase):
    def test_hours_accept_valid_decimal(self):
        self.assertEqual(_hours("1.25"), Decimal("1.25"))

    def test_hours_reject_more_than_one_day(self):
        with self.assertRaises(TimeTrackingError):
            _hours("24.01")

    def test_hours_reject_more_than_two_decimal_places(self):
        with self.assertRaises(TimeTrackingError):
            _hours("1.255")

    def test_hourly_rate_accepts_empty_as_unknown(self):
        self.assertIsNone(_rate(""))

    def test_hourly_rate_rejects_negative_value(self):
        with self.assertRaises(TimeTrackingError):
            _rate("-1")

    def test_entry_date_uses_iso_format(self):
        self.assertEqual(_date("2026-12-01"), date(2026,12,1))

    def test_entry_date_rejects_invalid_format(self):
        with self.assertRaises(TimeTrackingError):
            _date("01/12/2026")

    def test_time_tracking_routes_are_registered(self):
        project_id=uuid4()
        self.assertEqual(resolve(f"/api/pilot/projects/{project_id}/time-entries/").url_name,"pilot-project-time-entries")
        self.assertEqual(resolve(f"/api/pilot/projects/{project_id}/financials/").url_name,"pilot-project-financials")
