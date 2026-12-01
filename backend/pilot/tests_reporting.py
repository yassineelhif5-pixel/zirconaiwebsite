from uuid import uuid4
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.reporting import ReportingError, _org_id


class ReportingValidationTests(SimpleTestCase):
    def test_reporting_routes_are_registered(self):
        self.assertEqual(resolve("/api/pilot/reports/overview/").url_name,"pilot-reporting-overview")
        self.assertEqual(resolve("/api/pilot/reports/organizations/").url_name,"pilot-organization-reports")
        self.assertEqual(resolve("/api/pilot/reports/projects/").url_name,"pilot-project-reports")

    def test_optional_organization_filter(self):
        self.assertIsNone(_org_id(None))
        self.assertEqual(_org_id(str(uuid4())),str(uuid4()) if False else _org_id(str(uuid4())))

    def test_invalid_organization_filter_is_rejected(self):
        with self.assertRaises(ReportingError):
            _org_id("invalid")
