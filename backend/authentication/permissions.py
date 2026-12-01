from django.db import DatabaseError, connection
from rest_framework.permissions import BasePermission


class IsPilotUser(BasePermission):
    message = "Pilot administrator access is required."

    def has_permission(self, request, view):
        if not getattr(request.user, "is_authenticated", False):
            return False
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT enabled FROM public.platform_pilots WHERE user_id = %s",
                    [str(request.user.id)],
                )
                row = cursor.fetchone()
            return bool(row and row[0] is True)
        except DatabaseError:
            # Fail closed: database errors must never grant administrative access.
            return False
