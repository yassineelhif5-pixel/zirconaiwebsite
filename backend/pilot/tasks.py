from datetime import date
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError, connection, transaction

from .crm import CRMConflict, CRMNotFound, CRMValidationError, _clean_text, _uuid


TASK_STATUSES = {"todo", "in_progress", "blocked", "done", "cancelled"}
TASK_PRIORITIES = {"low", "medium", "high", "critical"}


def _validate_project(project_id, organization_id):
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT p.id FROM public.projects p
               JOIN public.organizations o ON o.id = p.organization_id
               WHERE p.id = %s AND p.organization_id = %s AND o.status = 'active'""",
            [project_id, organization_id],
        )
        if cursor.fetchone() is None:
            raise CRMValidationError("The project does not belong to this active organization.")


def _validate_assignee(organization_id, user_id):
    if user_id is None:
        return
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT 1 FROM public.organization_memberships
               WHERE organization_id = %s AND user_id = %s""",
            [organization_id, user_id],
        )
        if cursor.fetchone() is None:
            raise CRMValidationError("The assignee must be a member of this organization.")


def _validate_milestone(project_id, milestone_id):
    if milestone_id is None:
        return
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT 1 FROM public.project_milestones WHERE id = %s AND project_id = %s",
            [milestone_id, project_id],
        )
        if cursor.fetchone() is None:
            raise CRMValidationError("The milestone must belong to this project.")


def _date_value(value, field):
    if value in (None, ""):
        return None
    try:
        return date.fromisoformat(value).isoformat() if isinstance(value, str) else value.isoformat()
    except (ValueError, TypeError, AttributeError):
        raise CRMValidationError(f"{field} must use YYYY-MM-DD format.")


def _hours_value(value, field):
    if value in (None, ""):
        return None
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise CRMValidationError(f"{field} must be a valid number.")
    if not number.is_finite() or number < 0 or number > Decimal("999999.99"):
        raise CRMValidationError(f"{field} must be between 0 and 999999.99.")
    return number


def _planning_values(start, end, progress, estimated, actual):
    start = _date_value(start, "planned_start_at")
    end = _date_value(end, "planned_end_at")
    if start and end and end < start:
        raise CRMValidationError("planned_end_at cannot be earlier than planned_start_at.")
    try:
        progress = int(progress)
    except (ValueError, TypeError):
        raise CRMValidationError("progress_percent must be an integer between 0 and 100.")
    if progress < 0 or progress > 100:
        raise CRMValidationError("progress_percent must be between 0 and 100.")
    return start, end, progress, _hours_value(estimated, "estimated_hours"), _hours_value(actual, "actual_hours")


def task_summary(*, organization_id=None, project_id=None):
    clauses, params = [], []
    if organization_id:
        clauses.append("organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    if project_id:
        clauses.append("project_id = %s")
        params.append(_uuid(project_id, "project_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT status, COUNT(*)::integer FROM public.project_tasks{where_sql} GROUP BY status",
            params,
        )
        statuses = dict(cursor.fetchall())
        cursor.execute(
            f"SELECT COUNT(*) FROM public.project_tasks{where_sql}",
            params,
        )
        total = cursor.fetchone()[0]
        cursor.execute(
            f"""SELECT COUNT(*) FROM public.project_tasks
                {where_sql + ' AND ' if where_sql else ' WHERE '}
                due_at < NOW() AND status NOT IN ('done','cancelled')""",
            params,
        )
        overdue = cursor.fetchone()[0]
    return {"tasks_total": total, "tasks_by_status": statuses, "tasks_overdue": overdue}


def list_tasks(*, organization_id=None, project_id=None, status="", priority="", assigned_to=None,
               search="", limit=50, offset=0):
    clauses, params = [], []
    if organization_id:
        clauses.append("t.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    if project_id:
        clauses.append("t.project_id = %s")
        params.append(_uuid(project_id, "project_id"))
    if status:
        if status not in TASK_STATUSES:
            raise CRMValidationError("Unsupported task status.")
        clauses.append("t.status = %s")
        params.append(status)
    if priority:
        if priority not in TASK_PRIORITIES:
            raise CRMValidationError("Unsupported task priority.")
        clauses.append("t.priority = %s")
        params.append(priority)
    if assigned_to:
        clauses.append("t.assigned_to = %s")
        params.append(_uuid(assigned_to, "assigned_to"))
    if search:
        clauses.append("(t.title ILIKE %s OR t.description ILIKE %s OR p.name ILIKE %s)")
        params.extend([f"%{search}%"] * 3)
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    fields = ("id", "organization_id", "project_id", "project_name", "milestone_id", "title",
              "description", "status", "priority", "assigned_to", "assignee_email", "due_at",
              "created_at", "updated_at", "planned_start_at", "planned_end_at",
              "progress_percent", "estimated_hours", "actual_hours")
    with connection.cursor() as cursor:
        cursor.execute(
            f"""SELECT t.id, t.organization_id, t.project_id, p.name, t.milestone_id,
                       t.title, t.description, t.status, t.priority, t.assigned_to,
                       u.email, t.due_at, t.created_at, t.updated_at,
                       t.planned_start_at, t.planned_end_at, t.progress_percent,
                       t.estimated_hours, t.actual_hours
                FROM public.project_tasks t
                JOIN public.projects p ON p.id = t.project_id
                LEFT JOIN auth.users u ON u.id = t.assigned_to
                {where_sql}
                ORDER BY CASE t.priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1
                         WHEN 'medium' THEN 2 ELSE 3 END, t.due_at NULLS LAST, t.created_at DESC
                LIMIT %s OFFSET %s""",
            [*params, limit, offset],
        )
        rows = cursor.fetchall()
        cursor.execute(
            f"""SELECT COUNT(*) FROM public.project_tasks t
                JOIN public.projects p ON p.id = t.project_id {where_sql}""",
            params,
        )
        total = cursor.fetchone()[0]
    return {"items": [dict(zip(fields, row)) for row in rows], "total": total,
            "limit": limit, "offset": offset}


def create_task(*, organization_id, project_id, title, description=None, milestone_id=None,
                status="todo", priority="medium", assigned_to=None, due_at=None,
                planned_start_at=None, planned_end_at=None, progress_percent=0,
                estimated_hours=None, actual_hours=None):
    organization_id = _uuid(organization_id, "organization_id")
    project_id = _uuid(project_id, "project_id")
    _validate_project(project_id, organization_id)
    title = _clean_text(title, "title", 240, required=True)
    description = _clean_text(description, "description", 5000)
    if status not in TASK_STATUSES:
        raise CRMValidationError("Unsupported task status.")
    if priority not in TASK_PRIORITIES:
        raise CRMValidationError("Unsupported task priority.")
    milestone_id = _uuid(milestone_id, "milestone_id") if milestone_id else None
    assigned_to = _uuid(assigned_to, "assigned_to") if assigned_to else None
    _validate_milestone(project_id, milestone_id)
    _validate_assignee(organization_id, assigned_to)
    planned_start_at, planned_end_at, progress_percent, estimated_hours, actual_hours = _planning_values(
        planned_start_at, planned_end_at, progress_percent, estimated_hours, actual_hours)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO public.project_tasks
                   (organization_id, project_id, milestone_id, title, description,
                    status, priority, assigned_to, due_at, planned_start_at, planned_end_at,
                    progress_percent, estimated_hours, actual_hours)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                   RETURNING id, organization_id, project_id, milestone_id, title,
                             description, status, priority, assigned_to, due_at,
                             created_at, updated_at, planned_start_at, planned_end_at,
                             progress_percent, estimated_hours, actual_hours""",
                [organization_id, project_id, milestone_id, title, description,
                 status, priority, assigned_to, due_at or None, planned_start_at, planned_end_at,
                 progress_percent, estimated_hours, actual_hours],
            )
            row = cursor.fetchone()
    except IntegrityError as exc:
        raise CRMConflict("The task could not be created because a related record conflicts.") from exc
    return dict(zip(("id","organization_id","project_id","milestone_id","title","description",
                     "status","priority","assigned_to","due_at","created_at","updated_at",
                     "planned_start_at","planned_end_at","progress_percent","estimated_hours","actual_hours"), row))


def _validate_dependency_schedule(task_id, project_id, organization_id):
    from .critical_path import _add_workdays, _duration_between
    with connection.cursor() as cursor:
        cursor.execute("SELECT workdays FROM public.organization_work_calendars WHERE organization_id=%s",[organization_id])
        calendar=cursor.fetchone()
        workdays=set(calendar[0] if calendar else [1,2,3,4,5])
        cursor.execute("SELECT holiday_date FROM public.organization_calendar_holidays WHERE organization_id=%s",[organization_id])
        holidays={row[0] for row in cursor.fetchall()}
        cursor.execute("""SELECT d.dependency_type,d.lag_days,pred.planned_start_at,pred.planned_end_at,
                                 succ.planned_start_at,succ.planned_end_at
                          FROM public.project_task_dependencies d
                          JOIN public.project_tasks pred ON pred.id=d.predecessor_task_id
                          JOIN public.project_tasks succ ON succ.id=d.successor_task_id
                          WHERE d.project_id=%s AND (d.predecessor_task_id=%s OR d.successor_task_id=%s)""",
                       [project_id,task_id,task_id])
        dependencies=cursor.fetchall()
    for kind,lag,pred_start,pred_end,succ_start,succ_end in dependencies:
        if not all((pred_start,pred_end,succ_start,succ_end)):
            continue
        duration_pred=_duration_between(pred_start,pred_end,workdays,holidays)
        duration_succ=_duration_between(succ_start,succ_end,workdays,holidays)
        offset={"FS":duration_pred+int(lag),"SS":int(lag),
                "FF":duration_pred+int(lag)-duration_succ,
                "SF":int(lag)-duration_succ}.get(kind)
        required_start=_add_workdays(pred_start,offset,workdays,holidays)
        if succ_start < required_start:
            raise CRMValidationError(
                f"Planning incompatible avec la dépendance {kind}: le successeur doit commencer au plus tôt le {required_start.isoformat()}."
            )


def update_task(task_id, **changes):
    task_id = _uuid(task_id, "task_id")
    allowed = {"title", "description", "milestone_id", "status", "priority", "assigned_to", "due_at",
               "planned_start_at", "planned_end_at", "progress_percent", "estimated_hours", "actual_hours"}
    if not changes or set(changes) - allowed:
        raise CRMValidationError("No supported task fields were provided.")
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT organization_id, project_id FROM public.project_tasks WHERE id = %s FOR UPDATE",
                [task_id],
            )
            existing = cursor.fetchone()
            if existing is None:
                raise CRMNotFound("Task not found.")
            organization_id, project_id = map(str, existing)
            updates, params = [], []
            if "title" in changes:
                updates.append("title = %s"); params.append(_clean_text(changes["title"], "title", 240, required=True))
            if "description" in changes:
                updates.append("description = %s"); params.append(_clean_text(changes["description"], "description", 5000))
            if "status" in changes:
                if changes["status"] not in TASK_STATUSES: raise CRMValidationError("Unsupported task status.")
                updates.append("status = %s"); params.append(changes["status"])
            if "priority" in changes:
                if changes["priority"] not in TASK_PRIORITIES: raise CRMValidationError("Unsupported task priority.")
                updates.append("priority = %s"); params.append(changes["priority"])
            if "milestone_id" in changes:
                value = _uuid(changes["milestone_id"], "milestone_id") if changes["milestone_id"] else None
                _validate_milestone(project_id, value)
                updates.append("milestone_id = %s"); params.append(value)
            if "assigned_to" in changes:
                value = _uuid(changes["assigned_to"], "assigned_to") if changes["assigned_to"] else None
                _validate_assignee(organization_id, value)
                updates.append("assigned_to = %s"); params.append(value)
            planning_keys = {"planned_start_at", "planned_end_at", "progress_percent", "estimated_hours", "actual_hours"}
            if planning_keys.intersection(changes):
                cursor.execute(
                    "SELECT planned_start_at, planned_end_at, progress_percent, estimated_hours, actual_hours FROM public.project_tasks WHERE id = %s",
                    [task_id],
                )
                existing_planning = cursor.fetchone()
                values = dict(zip(("planned_start_at","planned_end_at","progress_percent","estimated_hours","actual_hours"), existing_planning))
                values.update({key: value for key, value in changes.items() if key in planning_keys})
                start, end, progress, estimated, actual = _planning_values(
                    values["planned_start_at"], values["planned_end_at"], values["progress_percent"],
                    values["estimated_hours"], values["actual_hours"])
                for column, value in (("planned_start_at",start),("planned_end_at",end),
                                      ("progress_percent",progress),("estimated_hours",estimated),("actual_hours",actual)):
                    if column in changes:
                        updates.append(f"{column} = %s"); params.append(value)
            if "due_at" in changes:
                updates.append("due_at = %s"); params.append(changes["due_at"] or None)
            updates.append("updated_at = NOW()")
            params.append(task_id)
            cursor.execute(
                f"""UPDATE public.project_tasks SET {', '.join(updates)}
                    WHERE id = %s
                    RETURNING id, organization_id, project_id, milestone_id, title, description,
                              status, priority, assigned_to, due_at, created_at, updated_at,
                              planned_start_at, planned_end_at, progress_percent, estimated_hours, actual_hours""",
                params,
            )
            row = cursor.fetchone()
            if {"planned_start_at","planned_end_at"}.intersection(changes):
                _validate_dependency_schedule(task_id, project_id, organization_id)
    return dict(zip(("id","organization_id","project_id","milestone_id","title","description",
                     "status","priority","assigned_to","due_at","created_at","updated_at",
                     "planned_start_at","planned_end_at","progress_percent","estimated_hours","actual_hours"), row))
