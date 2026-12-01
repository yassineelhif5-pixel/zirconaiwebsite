from uuid import uuid4
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.notifications import NotificationError, _uuid


class NotificationServiceTests(SimpleTestCase):
    def test_notification_routes_are_registered(self):
        notification=uuid4()
        self.assertEqual(resolve("/api/client/notifications/").url_name,"client-notifications")
        self.assertEqual(resolve(f"/api/client/notifications/{notification}/read/").url_name,"client-notification-read")
        self.assertEqual(resolve("/api/client/notifications/read-all/").url_name,"client-notifications-read-all")

    def test_notification_uuid_validation(self):
        value=str(uuid4())
        self.assertEqual(_uuid(value,"user_id"),value)
        with self.assertRaises(NotificationError):
            _uuid("invalid","user_id")
