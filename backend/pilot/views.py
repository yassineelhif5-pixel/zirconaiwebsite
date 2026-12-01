from django.db import DatabaseError, connection
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from authentication.permissions import IsPilotUser


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": str(request.user.id),
            "email": request.user.email,
        })


class PilotOverviewView(APIView):
    permission_classes = [IsAuthenticated, IsPilotUser]

    # Fixed allow-listed table names only; never interpolate user input into SQL.
    METRICS = {
        "organizations": "public.organizations",
        "memberships": "public.organization_memberships",
        "projects": "public.projects",
        "crm_contacts": "public.crm_contacts",
        "crm_opportunities": "public.crm_opportunities",
        "service_requests": "public.service_requests",
        "incidents": "public.incidents",
        "ai_agent_runs": "public.ai_agent_runs",
        "pending_approvals": "public.approval_requests",
    }

    def get(self, request):
        counts = {}
        try:
            with connection.cursor() as cursor:
                for key, table in self.METRICS.items():
                    extra = " WHERE status = 'pending'" if key == "pending_approvals" else ""
                    cursor.execute(f"SELECT COUNT(*) FROM {table}{extra}")
                    counts[key] = cursor.fetchone()[0]
        except DatabaseError:
            return Response(
                {"detail": "Pilot overview is temporarily unavailable."},
                status=503,
            )

        return Response({
            "scope": "platform",
            "metrics": counts,
            "generated_at": timezone.now().isoformat(),
        })
