from django.urls import path
from .licensing_views import (
    PilotLicensePlansView, PilotSubscriptionsView, PilotSubscriptionDetailView,
    ClientSubscriptionView,
)

urlpatterns = [
    path("pilot/licensing/plans/", PilotLicensePlansView.as_view(), name="pilot-license-plans"),
    path("pilot/licensing/subscriptions/", PilotSubscriptionsView.as_view(), name="pilot-subscriptions"),
    path("pilot/licensing/subscriptions/<uuid:subscription_id>/", PilotSubscriptionDetailView.as_view(), name="pilot-subscription-detail"),
    path("client/subscription/", ClientSubscriptionView.as_view(), name="client-subscription"),
]
