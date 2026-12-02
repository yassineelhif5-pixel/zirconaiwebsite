from uuid import uuid4
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.risk_register import RiskRegisterError, _uuid, _clean


class ProjectRiskRegisterTests(SimpleTestCase):
    def test_risk_routes_are_registered(self):
        item=uuid4()
        self.assertEqual(resolve("/api/pilot/project-risks/").url_name,"pilot-project-risks")
        self.assertEqual(resolve(f"/api/pilot/project-risks/{item}/").url_name,"pilot-project-risk-detail")

    def test_uuid_validation(self):
        value=str(uuid4())
        self.assertEqual(_uuid(value,"project_id"),value)
        with self.assertRaises(RiskRegisterError):_uuid("invalid","project_id")

    def test_title_is_required_and_trimmed(self):
        with self.assertRaises(RiskRegisterError):_clean("  ","title",200,True)
        self.assertEqual(_clean("  title  ","title",200,True),"title")

    def test_title_length_is_limited(self):
        with self.assertRaises(RiskRegisterError):_clean("x"*201,"title",200,True)
