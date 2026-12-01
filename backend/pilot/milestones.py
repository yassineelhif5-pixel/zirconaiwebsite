from datetime import date
from django.db import IntegrityError, connection, transaction

from .crm import CRMConflict, CRMNotFound, CRMValidationError, _clean_text, _uuid
from .tasks import _validate_project


MILESTONE_STATUSES = {"planned", "in_progress", "completed", "blocked", "cancelled"}


def list_milestones(*, organization_id=None, project_id=None, status="", search="", limit=50, offset=0):
    clauses, params = [], []
    if organization_id:
        clauses.append("m.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    if project_id:
        clauses.append("m.project_id = %s")
        params.append(_uuid(project_id, "project_id"))
    if status:
        if status not in MILESTONE_STATUSES:
            raise CRMValidationError("Unsupported milestone status.")
        clauses.append("m.status = %s")
        params.append(status)
    if search:
        clauses.append("(m.name ILIKE %s OR m.description ILIKE %s OR p.name ILIKE %s)")
        params.extend([f"%{search}%"] * 3)
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    fields = ("id", "organization_id", "project_id", "project_name", "name", "description",
              "due_date", "status", "created_at", "updated_at", "tasks_total", "tasks_completed")
    with connection.cursor() as cursor:
        cursor.execute(
            f"""SELECT m.id, m.organization_id, m.project_id, p.name, m.name, m.description,
                       m.due_date, m.status, m.created_at, m.updated_at,
                       COUNT(t.id)::integer,
                       COUNT(t.id) FILTER (WHERE t.status = 'done')::integer
                FROM public.project_milestones m
                JOIN public.projects p ON p.id = m.project_id
                LEFT JOIN public.project_tasks t ON t.milestone_id = m.id
                {where_sql}
                GROUP BY m.id, p.name
                ORDER BY m.due_date NULLS LAST, m.created_at DESC
                LIMIT %s OFFSET %s""",
            [*params, limit, offset],
        )
        rows = cursor.fetchall()
        cursor.execute(
            f"""SELECT COUNT(*) FROM public.project_milestones m
                JOIN public.projects p ON p.id = m.project_id {where_sql}""",
            params,
        )
        total = cursor.fetchone()[0]
    return {"items": [dict(zip(fields, row)) for row in rows], "total": total,
            "limit": limit, "offset": offset}


def create_milestone(*, organization_id, project_id, name, description=None, due_date=None, status="planned"):
    organization_id = _uuid(organization_id, "organization_id")
    project_id = _uuid(project_id, "project_id")
    _validate_project(project_id, organization_id)
    name = _clean_text(name, "name", 200, required=True)
    description = _clean_text(description, "description", 5000)
    if status not in MILESTONE_STATUSES:
        raise CRMValidationError("Unsupported milestone status.")
    if due_date:
        try:
            due_date = date.fromisoformat(due_date).isoformat() if isinstance(due_date, str) else due_date.isoformat()
        except (ValueError, TypeError, AttributeError):
            raise CRMValidationError("due_date must use YYYY-MM-DD format.")
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO public.project_milestones
                   (organization_id, project_id, name, description, due_date, status)
                   VALUES (%s,%s,%s,%s,%s,%s)
                   RETURNING id, organization_id, project_id, name, description, due_date, status, created_at, updated_at""",
                [organization_id, project_id, name, description, due_date or None, status],
            )
            row = cursor.fetchone()
    except IntegrityError as exc:
        raise CRMConflict("The milestone could not be created because a related record conflicts.") from exc
    return dict(zip(("id","organization_id","project_id","name","description","due_date","status","created_at","updated_at"), row))


def update_milestone(milestone_id, **changes):
    milestone_id = _uuid(milestone_id, "milestone_id")
    allowed = {"name", "description", "due_date", "status"}
    if not changes or set(changes) - allowed:
        raise CRMValidationError("No supported milestone fields were provided.")
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM public.project_milestones WHERE id = %s FOR UPDATE", [milestone_id])
            if cursor.fetchone() is None:
                raise CRMNotFound("Milestone not found.")
            updates, params = [], []
            if "name" in changes:
                updates.append("name = %s")
                params.append(_clean_text(changes["name"], "name", 200, required=True))
            if "description" in changes:
                updates.append("description = %s")
                params.append(_clean_text(changes["description"], "description", 5000))
            if "status" in changes:
                if changes["status"] not in MILESTONE_STATUSES:
                    raise CRMValidationError("Unsupported milestone status.")
                updates.append("status = %s")
                params.append(changes["status"])
            if "due_date" in changes:
                value = changes["due_date"]
                if value:
                    try:
                        value = date.fromisoformat(value).isoformat() if isinstance(value, str) else value.isoformat()
                    except (ValueError, TypeError, AttributeError):
                        raise CRMValidationError("due_date must use YYYY-MM-DD format.")
                updates.append("due_date = %s")
                params.append(value or None)
            updates.append("updated_at = NOW()")
            params.append(milestone_id)
            cursor.execute(
                f"""UPDATE public.project_milestones SET {', '.join(updates)}
                    WHERE id = %s
                    RETURNING id, organization_id, project_id, name, description, due_date, status, created_at, updated_at""",
                params,
            )
            row = cursor.fetchone()
    return dict(zip(("id","organization_id","project_id","name","description","due_date","status","created_at","updated_at"), row))
