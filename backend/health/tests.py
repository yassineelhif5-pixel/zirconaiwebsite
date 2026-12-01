from django.test import Client, SimpleTestCase


class HealthEndpointTests(SimpleTestCase):
    def test_health_endpoint_returns_json(self):
        response = Client().get("/api/health/")
        self.assertIn(response.status_code, (200, 503))
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIn(response.json()["status"], ("ok", "degraded"))
        self.assertIn(response.json()["database"], ("ok", "not_configured", "unavailable"))

    def test_health_endpoint_rejects_non_get(self):
        response = Client().post("/api/health/")
        self.assertEqual(response.status_code, 405)
