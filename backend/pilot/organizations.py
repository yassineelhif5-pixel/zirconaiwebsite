from django.db import IntegrityError, connection, transaction
from django.utils.text import slugify


ALLOWED_STATUSES = {"active", "suspended", "archived"}
ALLOWED_ROLES = {
    "owner", "admin", "project_manager", "tech_lead", "developer",
    "support", "client_admin", "client_user", "observer",
}


class OrganizationConflict(Exception):
    pass


class OrganizationNotFound(Exception):
    pass


class InvalidOrganization(Exception):
    pass


def _organization_exists(organization_id):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM public.organizations WHERE id = %s", [str(organization_id)])
        return cursor.fetchone() is not None


def list_organizations(*, search="", status="", limit=25, offset=0):
    clauses = []
    params = []
    if search:
        clauses.append("(o.name ILIKE %s OR o.slug ILIKE %s)")
        params.extend([f"%{search}%", f"%{search}%"])
    if status:
        clauses.append("o.status = %s")
        params.append(status)
    where_sql = f" WHERE {' AND '.join(clauses)}" if clauses else ""

    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT o.id, o.name, o.slug, o.status, o.created_at, o.updated_at,
                   COUNT(m.id)::integer AS member_count
            FROM public.organizations o
            LEFT JOIN public.organization_memberships m ON m.organization_id = o.id
            {where_sql}
            GROUP BY o.id
            ORDER BY o.created_at DESC, o.name ASC
            LIMIT %s OFFSET %s
            """,
            [*params, limit, offset],
        )
        rows = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM public.organizations o{where_sql}", params)
        total = cursor.fetchone()[0]

    fields = ("id", "name", "slug", "status", "created_at", "updated_at", "member_count")
    return {
        "items": [dict(zip(fields, row)) for row in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def create_organization(*, name, slug="", owner_user_id=None):
    clean_name = " ".join((name or "").split())
    clean_slug = slugify(slug or clean_name)
    if not clean_name or len(clean_name) > 160:
        raise InvalidOrganization("Organization name must contain 1 to 160 characters.")
    if not clean_slug or len(clean_slug) > 80:
        raise InvalidOrganization("A valid organization slug could not be generated.")
    if owner_user_id:
        try:
            from uuid import UUID
            owner_user_id = str(UUID(str(owner_user_id)))
        except (ValueError, TypeError, AttributeError):
            raise InvalidOrganization("owner_user_id must be a valid UUID.")
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO public.organizations (name, slug, status)
                    VALUES (%s, %s, 'active')
                    RETURNING id, name, slug, status, created_at, updated_at
                    """,
                    [clean_name, clean_slug],
                )
                row = cursor.fetchone()
                if owner_user_id:
                    cursor.execute(
                        "SELECT 1 FROM auth.users WHERE id = %s",
                        [owner_user_id],
                    )
                    if cursor.fetchone() is None:
                        raise InvalidOrganization("The selected owner does not exist in Supabase Auth.")
                    cursor.execute(
                        """
                        INSERT INTO public.organization_memberships
                            (organization_id, user_id, role)
                        VALUES (%s, %s, 'owner')
                        """,
                        [str(row[0]), owner_user_id],
                    )
    except IntegrityError as exc:
        raise OrganizationConflict("This organization slug is already in use.") from exc

    fields = ("id", "name", "slug", "status", "created_at", "updated_at")
    return dict(zip(fields, row))


def update_organization(organization_id, *, name=None, status=None):
    if name is None and status is None:
        raise InvalidOrganization("Provide at least one field to update.")
    if name is not None:
        if not isinstance(name, str):
            raise InvalidOrganization("Organization name must be a string.")
        name = " ".join(name.split())
        if not name or len(name) > 160:
            raise InvalidOrganization("Organization name must contain 1 to 160 characters.")
    if status is not None and (not isinstance(status, str) or status not in ALLOWED_STATUSES):
        raise InvalidOrganization("Unsupported organization status.")

    updates = []
    params = []
    if name is not None:
        updates.append("name = %s")
        params.append(name)
    if status is not None:
        updates.append("status = %s")
        params.append(status)
    updates.append("updated_at = NOW()")
    params.append(str(organization_id))

    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            UPDATE public.organizations
            SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, name, slug, status, created_at, updated_at
            """,
            params,
        )
        row = cursor.fetchone()
    if row is None:
        raise OrganizationNotFound("Organization not found.")
    return dict(zip(("id", "name", "slug", "status", "created_at", "updated_at"), row))


def list_members(organization_id):
    if not _organization_exists(organization_id):
        raise OrganizationNotFound("Organization not found.")
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT m.id, m.user_id, u.email, m.role, m.created_at
            FROM public.organization_memberships m
            LEFT JOIN auth.users u ON u.id = m.user_id
            WHERE m.organization_id = %s
            ORDER BY m.created_at ASC
            """,
            [str(organization_id)],
        )
        rows = cursor.fetchall()
    fields = ("id", "user_id", "email", "role", "created_at")
    return [dict(zip(fields, row)) for row in rows]


def add_member(organization_id, *, user_id, role):
    from uuid import UUID
    try:
        user_id = str(UUID(str(user_id)))
    except (ValueError, TypeError, AttributeError):
        raise InvalidOrganization("user_id must be a valid UUID.")
    if not isinstance(role, str) or role not in ALLOWED_ROLES:
        raise InvalidOrganization("Unsupported organization role.")
    if not _organization_exists(organization_id):
        raise OrganizationNotFound("Organization not found.")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM auth.users WHERE id = %s", [user_id])
            if cursor.fetchone() is None:
                raise InvalidOrganization("The selected user does not exist in Supabase Auth.")
            cursor.execute(
                """
                INSERT INTO public.organization_memberships (organization_id, user_id, role)
                VALUES (%s, %s, %s)
                RETURNING id, user_id, role, created_at
                """,
                [str(organization_id), user_id, role],
            )
            row = cursor.fetchone()
    except IntegrityError as exc:
        raise OrganizationConflict("This user is already a member of the organization.") from exc
    return dict(zip(("id", "user_id", "role", "created_at"), row))


def update_member(organization_id, membership_id, *, role):
    from uuid import UUID
    try:
        membership_id = str(UUID(str(membership_id)))
    except (ValueError, TypeError, AttributeError):
        raise InvalidOrganization("membership_id must be a valid UUID.")
    if not isinstance(role, str) or role not in ALLOWED_ROLES:
        raise InvalidOrganization("Unsupported organization role.")
    if not _organization_exists(organization_id):
        raise OrganizationNotFound("Organization not found.")
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM public.organizations WHERE id = %s FOR UPDATE", [str(organization_id)])
            if cursor.fetchone() is None:
                raise OrganizationNotFound("Organization not found.")
            cursor.execute("SELECT role FROM public.organization_memberships WHERE id = %s AND organization_id = %s FOR UPDATE", [membership_id, str(organization_id)])
            row = cursor.fetchone()
            if row is None:
                raise OrganizationNotFound("Organization member not found.")
            if row[0] == "owner" and role != "owner":
                cursor.execute("SELECT COUNT(*) FROM public.organization_memberships WHERE organization_id = %s AND role = 'owner'", [str(organization_id)])
                if cursor.fetchone()[0] <= 1:
                    raise InvalidOrganization("The last organization owner cannot be demoted.")
            cursor.execute("UPDATE public.organization_memberships SET role = %s WHERE id = %s AND organization_id = %s RETURNING id, user_id, role, created_at", [role, membership_id, str(organization_id)])
            updated = cursor.fetchone()
    return dict(zip(("id", "user_id", "role", "created_at"), updated))


def remove_member(organization_id, membership_id):
    from uuid import UUID
    try:
        membership_id = str(UUID(str(membership_id)))
    except (ValueError, TypeError, AttributeError):
        raise InvalidOrganization("membership_id must be a valid UUID.")
    if not _organization_exists(organization_id):
        raise OrganizationNotFound("Organization not found.")
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT role FROM public.organization_memberships WHERE id = %s AND organization_id = %s FOR UPDATE", [membership_id, str(organization_id)])
            row = cursor.fetchone()
            if row is None:
                raise OrganizationNotFound("Organization member not found.")
            if row[0] == "owner":
                cursor.execute("SELECT COUNT(*) FROM public.organization_memberships WHERE organization_id = %s AND role = 'owner'", [str(organization_id)])
                if cursor.fetchone()[0] <= 1:
                    raise InvalidOrganization("The last organization owner cannot be removed.")
            cursor.execute("DELETE FROM public.organization_memberships WHERE id = %s AND organization_id = %s", [membership_id, str(organization_id)])
    return {"id": membership_id, "removed": True}


def invite_member(organization_id, *, email, role, invited_by=None):
    """Invite a new Supabase Auth user and attach the identity to an organization."""
    from django.conf import settings
    from django.core.validators import validate_email
    from django.core.exceptions import ValidationError
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen
    from urllib.error import HTTPError, URLError
    import json

    clean_email = (email or "").strip().lower()
    try:
        validate_email(clean_email)
    except ValidationError as exc:
        raise InvalidOrganization("A valid email address is required.") from exc
    if len(clean_email) > 254:
        raise InvalidOrganization("Email address is too long.")
    if not isinstance(role, str) or role not in ALLOWED_ROLES:
        raise InvalidOrganization("Unsupported organization role.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT status FROM public.organizations WHERE id=%s", [str(organization_id)])
        organization = cursor.fetchone()
        if organization is None:
            raise OrganizationNotFound("Organization not found.")
        if organization[0] != "active":
            raise InvalidOrganization("Invitations are only allowed for active organizations.")
        cursor.execute(
            "SELECT user_id FROM public.zirconai_backend_find_auth_user_by_email(%s)",
            [clean_email],
        )
        auth_user = cursor.fetchone()
        if auth_user:
            cursor.execute(
                """SELECT id FROM public.organization_memberships
                   WHERE user_id=%s AND organization_id=%s LIMIT 1""",
                [auth_user[0], str(organization_id)],
            )
            membership = cursor.fetchone()
            existing = (auth_user[0], membership[0] if membership else None)
        else:
            existing = None
    if existing:
        if existing[1]:
            raise OrganizationConflict("This email is already a member of the organization.")
        member = add_member(organization_id, user_id=existing[0], role=role)
        return {"invited": False, "email": clean_email, "member": member}

    service_key = getattr(settings, "SUPABASE_SERVICE_ROLE_KEY", "")
    if not service_key or len(service_key) < 32:
        raise InvalidOrganization("Email invitations are not configured. Set SUPABASE_SERVICE_ROLE_KEY on the Django server.")
    base_url = getattr(settings, "SUPABASE_URL", "").rstrip("/")
    if not base_url.startswith("https://"):
        raise InvalidOrganization("Supabase Auth URL is not configured securely.")
    redirect = getattr(settings, "SUPABASE_INVITE_REDIRECT_URL", "")
    query = "?" + urlencode({"redirect_to": redirect}) if redirect else ""
    payload = json.dumps({
        "email": clean_email,
        "data": {"organization_id": str(organization_id), "organization_role": role},
    }).encode("utf-8")
    request = Request(
        base_url + "/auth/v1/invite" + query,
        data=payload,
        headers={
            "apikey": service_key,
            "Authorization": "Bearer " + service_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (400, 409, 422):
            raise OrganizationConflict("Supabase Auth refused this invitation. The email may already have an account; add that account using its existing UUID.") from exc
        raise OrganizationConflict("Supabase Auth could not send the invitation. Check the Auth email configuration.") from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise OrganizationConflict("Supabase Auth is temporarily unavailable; no membership was created.") from exc

    user_id = result.get("id") if isinstance(result, dict) else None
    if not user_id:
        raise OrganizationConflict("Supabase Auth did not return an invited user identity.")
    try:
        member = add_member(organization_id, user_id=user_id, role=role)
    except Exception as exc:
        raise OrganizationConflict("The invitation was sent, but the membership could not be attached. Reconcile this invited account before retrying.") from exc
    return {"invited": True, "email": clean_email, "member": member}
