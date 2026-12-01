from django.db import DatabaseError, connection
from rest_framework.permissions import BasePermission


def is_enabled_pilot(user_id):
    """Read the global Pilot registry; fail closed if the database is unavailable."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT enabled FROM public.platform_pilots WHERE user_id = %s",
                [str(user_id)],
            )
            row = cursor.fetchone()
        return bool(row and row[0] is True)
    except DatabaseError:
        return False


class IsPilotUser(BasePermission):
    message = "Pilot administrator access is required."

    def has_permission(self, request, view):
        if not getattr(request.user, "is_authenticated", False):
            return False
        return is_enabled_pilot(request.user.id)
