from uuid import UUID

from django.db import IntegrityError, connection

from .crm import CRMConflict, CRMNotFound, CRMValidationError, _clean_text, _uuid


PROJECT_STAGES = {"discovery", "planning", "execution", "closure"}
PROJECT_STATUSES = {"active", "on_hold", "completed", "cancelled"}


def _validate_org(organization_id):
    with connection.cursor() as cursor:
        cursor.execute("SELECT id FROM public.organizations WHERE id = %s AND status = 'active'", [organization_id])
        if cursor.fetchone() is None:
            raise CRMValidationError("The organization does not exist or is not active.")


def project_summary():
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM public.projects")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT status, COUNT(*)::integer FROM public.projects GROUP BY status")
        statuses = dict(cursor.fetchall())
        cursor.execute("SELECT lifecycle_stage, COUNT(*)::integer FROM public.projects GROUP BY lifecycle_stage")
        stages = dict(cursor.fetchall())
        cursor.execute("SELECT COUNT(DISTINCT organization_id) FROM public.projects")
        organizations = cursor.fetchone()[0]
    return {"projects_total": total, "projects_by_status": statuses,
            "projects_by_stage": stages, "organizations_with_projects": organizations}


def list_projects(*, search="", status="", lifecycle_stage="", organization_id=None, limit=25, offset=0):
    clauses, params = [], []
    if search:
        clauses.append("(p.name ILIKE %s OR p.code ILIKE %s OR p.description ILIKE %s OR o.name ILIKE %s)")
        params.extend([f"%{search}%"] * 4)
    if status:
        clauses.append("p.status = %s")
        params.append(status)
    if lifecycle_stage:
        clauses.append("p.lifecycle_stage = %s")
        params.append(lifecycle_stage)
    if organization_id:
        clauses.append("p.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    fields = ("id", "organization_id", "organization_name", "code", "name", "description",
              "lifecycle_stage", "status", "created_by", "created_at", "updated_at")
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT p.id, p.organization_id, o.name, p.code, p.name, p.description,
                   p.lifecycle_stage, p.status, p.created_by, p.created_at, p.updated_at
            FROM public.projects p
            JOIN public.organizations o ON o.id = p.organization_id
            {where_sql}
            ORDER BY p.created_at DESC LIMIT %s OFFSET %s
            """, [*params, limit, offset])
        rows = cursor.fetchall()
        cursor.execute(
            f"SELECT COUNT(*) FROM public.projects p JOIN public.organizations o ON o.id = p.organization_id{where_sql}",
            params)
        total = cursor.fetchone()[0]
    return {"items": [dict(zip(fields, row)) for row in rows], "total": total, "limit": limit, "offset": offset}


def create_project(*, organization_id, code, name, description=None, lifecycle_stage="discovery",
                   status="active", created_by=None):
    organization_id = _uuid(organization_id, "organization_id")
    _validate_org(organization_id)
    code = _clean_text(code, "code", 60, required=True)
    name = _clean_text(name, "name", 200, required=True)
    description = _clean_text(description, "description", 5000)
    if not isinstance(lifecycle_stage, str) or lifecycle_stage not in PROJECT_STAGES:
        raise CRMValidationError("Unsupported project lifecycle stage.")
    if not isinstance(status, str) or status not in PROJECT_STATUSES:
        raise CRMValidationError("Unsupported project status.")
    if created_by is not None:
        created_by = _uuid(created_by, "created_by")
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO public.projects
                  (organization_id, code, name, description, lifecycle_stage, status, created_by)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
                RETURNING id, organization_id, code, name, description, lifecycle_stage,
                          status, created_by, created_at, updated_at
                """,
                [organization_id, code, name, description, lifecycle_stage, status, created_by])
            row = cursor.fetchone()
    except IntegrityError:
        raise CRMConflict("A project with this code already exists in this organization.")
    fields = ("id", "organization_id", "code", "name", "description", "lifecycle_stage",
              "status", "created_by", "created_at", "updated_at")
    return dict(zip(fields, row))


def update_project(project_id, **changes):
    project_id = _uuid(project_id, "project_id")
    updates, params = [], []
    for field, max_length in (("code", 60), ("name", 200), ("description", 5000)):
        if field in changes:
            updates.append(f"{field} = %s")
            params.append(_clean_text(changes[field], field, max_length, required=field in {"code", "name"}))
    if "lifecycle_stage" in changes:
        value = changes["lifecycle_stage"]
        if not isinstance(value, str) or value not in PROJECT_STAGES:
            raise CRMValidationError("Unsupported project lifecycle stage.")
        updates.append("lifecycle_stage = %s")
        params.append(value)
    if "status" in changes:
        value = changes["status"]
        if not isinstance(value, str) or value not in PROJECT_STATUSES:
            raise CRMValidationError("Unsupported project status.")
        updates.append("status = %s")
        params.append(value)
    if not updates:
        raise CRMValidationError("No supported project fields were provided.")
    updates.append("updated_at = NOW()")
    params.append(project_id)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                UPDATE public.projects SET {', '.join(updates)}
                WHERE id = %s
                RETURNING id, organization_id, code, name, description, lifecycle_stage,
                          status, created_by, created_at, updated_at
                """, params)
            row = cursor.fetchone()
    except IntegrityError:
        raise CRMConflict("A project with this code already exists in this organization.")
    if row is None:
        raise CRMNotFound("Project not found.")
    fields = ("id", "organization_id", "code", "name", "description", "lifecycle_stage",
              "status", "created_by", "created_at", "updated_at")
    return dict(zip(fields, row))
