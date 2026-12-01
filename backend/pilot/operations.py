from uuid import UUID, uuid4

from django.db import IntegrityError, connection, transaction


REQUEST_TYPES = {"incident", "service_request", "change", "problem"}
REQUEST_PRIORITIES = {"low", "medium", "high", "critical"}
REQUEST_STATUSES = {"new", "assigned", "in_progress", "waiting", "resolved", "closed"}
INCIDENT_SEVERITIES = {"low", "medium", "high", "critical"}
INCIDENT_STATUSES = {"open", "investigating", "mitigating", "resolved", "closed"}


class OperationError(Exception):
    pass


class OperationNotFound(OperationError):
    pass


class OperationConflict(OperationError):
    pass


def _uuid(value, field):
    try:
        return str(UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        raise OperationError(f"{field} must be a valid UUID.")


def _organization_exists(organization_id):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM public.organizations WHERE id = %s", [organization_id])
        return cursor.fetchone() is not None


def operations_summary():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
              (SELECT COUNT(*) FROM public.service_requests WHERE status NOT IN ('resolved','closed')) AS open_requests,
              (SELECT COUNT(*) FROM public.service_requests WHERE status = 'new') AS new_requests,
              (SELECT COUNT(*) FROM public.incidents WHERE status NOT IN ('resolved','closed')) AS open_incidents,
              (SELECT COUNT(*) FROM public.incidents WHERE severity = 'critical' AND status NOT IN ('resolved','closed')) AS critical_incidents,
              (SELECT COUNT(*) FROM public.monitoring_resources WHERE enabled = true) AS monitored_resources,
              (SELECT COUNT(*) FROM public.maintenance_plans WHERE status = 'active' AND next_due_at <= NOW() + INTERVAL '30 days') AS maintenance_due
        """)
        row = cursor.fetchone()
    keys = ("open_requests", "new_requests", "open_incidents", "critical_incidents", "monitored_resources", "maintenance_due")
    return dict(zip(keys, row))


def list_service_requests(*, search="", status="", priority="", request_type="", organization_id="", limit=25, offset=0):
    clauses, params = [], []
    if search:
        clauses.append("(sr.reference ILIKE %s OR sr.title ILIKE %s OR COALESCE(sr.description,'') ILIKE %s)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
    for column, value in (("status", status), ("priority", priority), ("request_type", request_type)):
        if value:
            clauses.append(f"sr.{column} = %s")
            params.append(value)
    if organization_id:
        clauses.append("sr.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connection.cursor() as cursor:
        cursor.execute(f"""
            SELECT sr.id, sr.organization_id, o.name, sr.reference, sr.title, sr.description,
                   sr.request_type, sr.priority, sr.status, sr.requester_id, sr.assigned_to,
                   sr.created_at, sr.updated_at
            FROM public.service_requests sr
            JOIN public.organizations o ON o.id = sr.organization_id
            {where_sql}
            ORDER BY CASE sr.priority WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
                     sr.created_at DESC
            LIMIT %s OFFSET %s
        """, [*params, limit, offset])
        rows = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM public.service_requests sr{where_sql}", params)
        total = cursor.fetchone()[0]
    fields = ("id","organization_id","organization_name","reference","title","description","request_type","priority","status","requester_id","assigned_to","created_at","updated_at")
    return {"items":[dict(zip(fields,row)) for row in rows],"total":total,"limit":limit,"offset":offset}


def create_service_request(*, organization_id, title, description="", request_type="service_request", priority="medium", requester_id=None, assigned_to=None):
    organization_id = _uuid(organization_id, "organization_id")
    title = " ".join((title or "").split())
    if not title or len(title) > 200:
        raise OperationError("Title must contain 1 to 200 characters.")
    if request_type not in REQUEST_TYPES:
        raise OperationError("Unsupported request type.")
    if priority not in REQUEST_PRIORITIES:
        raise OperationError("Unsupported priority.")
    if not _organization_exists(organization_id):
        raise OperationNotFound("Organization not found.")
    if requester_id:
        requester_id = _uuid(requester_id, "requester_id")
    if assigned_to:
        assigned_to = _uuid(assigned_to, "assigned_to")
    reference = "SR-" + uuid4().hex[:12].upper()
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                for user_id in (requester_id, assigned_to):
                    if user_id:
                        cursor.execute("SELECT 1 FROM auth.users WHERE id = %s", [user_id])
                        if cursor.fetchone() is None:
                            raise OperationError("Requester or assignee does not exist in Supabase Auth.")
                cursor.execute("""
                    INSERT INTO public.service_requests
                      (organization_id, reference, title, description, request_type, priority, status, requester_id, assigned_to)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    RETURNING id, organization_id, reference, title, description, request_type, priority, status, requester_id, assigned_to, created_at, updated_at
                """, [organization_id, reference, title, description or None, request_type, priority, "assigned" if assigned_to else "new", requester_id, assigned_to])
                row = cursor.fetchone()
    except IntegrityError as exc:
        raise OperationConflict("A request with this reference already exists.") from exc
    fields = ("id","organization_id","reference","title","description","request_type","priority","status","requester_id","assigned_to","created_at","updated_at")
    return dict(zip(fields,row))


def update_service_request(request_id, *, status=None, priority=None, assigned_to=None, title=None, description=None):
    request_id = _uuid(request_id, "request_id")
    if status is not None and status not in REQUEST_STATUSES:
        raise OperationError("Unsupported request status.")
    if priority is not None and priority not in REQUEST_PRIORITIES:
        raise OperationError("Unsupported priority.")
    if assigned_to:
        assigned_to = _uuid(assigned_to, "assigned_to")
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM auth.users WHERE id = %s", [assigned_to])
            if cursor.fetchone() is None:
                raise OperationError("Assignee does not exist in Supabase Auth.")
    updates, params = [], []
    for field, value in (("status",status),("priority",priority),("assigned_to",assigned_to),("title",title),("description",description)):
        if value is not None:
            if field == "title":
                value = " ".join(value.split())
                if not value or len(value) > 200:
                    raise OperationError("Title must contain 1 to 200 characters.")
            updates.append(f"{field} = %s")
            params.append(value or None)
    if not updates:
        raise OperationError("Provide at least one field to update.")
    updates.append("updated_at = NOW()")
    params.append(request_id)
    with connection.cursor() as cursor:
        cursor.execute(f"""
            UPDATE public.service_requests SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, organization_id, reference, title, description, request_type, priority, status, requester_id, assigned_to, created_at, updated_at
        """, params)
        row = cursor.fetchone()
    if row is None:
        raise OperationNotFound("Service request not found.")
    fields = ("id","organization_id","reference","title","description","request_type","priority","status","requester_id","assigned_to","created_at","updated_at")
    return dict(zip(fields,row))


def list_incidents(*, search="", status="", severity="", organization_id="", limit=25, offset=0):
    clauses, params = [], []
    if search:
        clauses.append("i.title ILIKE %s")
        params.append(f"%{search}%")
    if status:
        clauses.append("i.status = %s")
        params.append(status)
    if severity:
        clauses.append("i.severity = %s")
        params.append(severity)
    if organization_id:
        clauses.append("i.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connection.cursor() as cursor:
        cursor.execute(f"""
            SELECT i.id, i.organization_id, o.name, i.application_id, i.monitoring_event_id,
                   i.title, i.severity, i.status, i.detected_at, i.resolved_at, i.created_at, i.updated_at
            FROM public.incidents i JOIN public.organizations o ON o.id = i.organization_id
            {where_sql}
            ORDER BY CASE i.severity WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
                     i.detected_at DESC
            LIMIT %s OFFSET %s
        """, [*params, limit, offset])
        rows = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM public.incidents i{where_sql}", params)
        total = cursor.fetchone()[0]
    fields = ("id","organization_id","organization_name","application_id","monitoring_event_id","title","severity","status","detected_at","resolved_at","created_at","updated_at")
    return {"items":[dict(zip(fields,row)) for row in rows],"total":total,"limit":limit,"offset":offset}


def update_incident(incident_id, *, status=None, severity=None):
    incident_id = _uuid(incident_id, "incident_id")
    if status is not None and status not in INCIDENT_STATUSES:
        raise OperationError("Unsupported incident status.")
    if severity is not None and severity not in INCIDENT_SEVERITIES:
        raise OperationError("Unsupported incident severity.")
    if status is None and severity is None:
        raise OperationError("Provide status or severity.")
    updates, params = [], []
    if status is not None:
        updates.append("status = %s"); params.append(status)
        if status in {"resolved","closed"}:
            updates.append("resolved_at = COALESCE(resolved_at, NOW())")
        else:
            updates.append("resolved_at = NULL")
    if severity is not None:
        updates.append("severity = %s"); params.append(severity)
    updates.append("updated_at = NOW()")
    params.append(incident_id)
    with connection.cursor() as cursor:
        cursor.execute(f"""
            UPDATE public.incidents SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, organization_id, title, severity, status, detected_at, resolved_at, created_at, updated_at
        """, params)
        row = cursor.fetchone()
    if row is None:
        raise OperationNotFound("Incident not found.")
    return dict(zip(("id","organization_id","title","severity","status","detected_at","resolved_at","created_at","updated_at"),row))


def list_maintenance_plans(*, organization_id="", status="", limit=25, offset=0):
    clauses, params = [], []
    if organization_id:
        clauses.append("mp.organization_id = %s"); params.append(_uuid(organization_id,"organization_id"))
    if status:
        clauses.append("mp.status = %s"); params.append(status)
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connection.cursor() as cursor:
        cursor.execute(f"""
            SELECT mp.id, mp.organization_id, o.name, mp.application_id, mp.maintenance_type,
                   mp.title, mp.description, mp.cadence, mp.next_due_at, mp.status, mp.created_at, mp.updated_at
            FROM public.maintenance_plans mp JOIN public.organizations o ON o.id = mp.organization_id
            {where_sql}
            ORDER BY mp.next_due_at NULLS LAST, mp.created_at DESC LIMIT %s OFFSET %s
        """, [*params, limit, offset])
        rows = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM public.maintenance_plans mp{where_sql}", params)
        total = cursor.fetchone()[0]
    fields=("id","organization_id","organization_name","application_id","maintenance_type","title","description","cadence","next_due_at","status","created_at","updated_at")
    return {"items":[dict(zip(fields,row)) for row in rows],"total":total,"limit":limit,"offset":offset}
