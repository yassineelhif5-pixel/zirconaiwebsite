from uuid import uuid4
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.resource_planning import ResourcePlanningError, _uuid, set_resource_capacity


class ResourcePlanningValidationTests(SimpleTestCase):
    def test_resource_routes_are_registered(self):
        org,user=uuid4(),uuid4()
        self.assertEqual(resolve(f"/api/pilot/organizations/{org}/resources/").url_name,"pilot-organization-resources")
        self.assertEqual(resolve(f"/api/pilot/organizations/{org}/resources/{user}/capacity/").url_name,"pilot-organization-resource-capacity")
        self.assertEqual(resolve(f"/api/pilot/organizations/{org}/resource-load/").url_name,"pilot-organization-resource-load")

    def test_uuid_validation(self):
        with self.assertRaises(ResourcePlanningError):
            _uuid("bad","user_id")

    def test_capacity_cannot_exceed_24_hours(self):
        with self.assertRaises(ResourcePlanningError):
            set_resource_capacity(str(uuid4()),str(uuid4()),25)

    def test_capacity_must_be_positive(self):
        with self.assertRaises(ResourcePlanningError):
            set_resource_capacity(str(uuid4()),str(uuid4()),0)
