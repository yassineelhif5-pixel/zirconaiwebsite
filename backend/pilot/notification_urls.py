from django.urls import path
from .notification_views import ClientNotificationsView, ClientNotificationReadView, ClientNotificationsReadAllView

urlpatterns=[
 path("client/notifications/",ClientNotificationsView.as_view(),name="client-notifications"),
 path("client/notifications/read-all/",ClientNotificationsReadAllView.as_view(),name="client-notifications-read-all"),
 path("client/notifications/<uuid:notification_id>/read/",ClientNotificationReadView.as_view(),name="client-notification-read"),
]
