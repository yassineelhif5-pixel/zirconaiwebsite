from django.db import IntegrityError, connection

from .crm import CRMConflict, CRMNotFound, CRMValidationError, _uuid


DEPENDENCY_TYPES = {"FS", "SS", "FF", "SF"}


def list_task_dependencies(*, project_id):
    project_id = _uuid(project_id, "project_id")
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT d.id, d.organization_id, d.project_id,
                      d.predecessor_task_id, pred.title,
                      d.successor_task_id, succ.title,
                      d.dependency_type, d.lag_days, d.created_at
               FROM public.project_task_dependencies d
               JOIN public.project_tasks pred ON pred.id = d.predecessor_task_id
               JOIN public.project_tasks succ ON succ.id = d.successor_task_id
               WHERE d.project_id = %s
               ORDER BY pred.title, succ.title""",
            [project_id],
        )
        rows = cursor.fetchall()
    fields = ("id", "organization_id", "project_id", "predecessor_task_id",
              "predecessor_title", "successor_task_id", "successor_title",
              "dependency_type", "lag_days", "created_at")
    return {"items": [dict(zip(fields, row)) for row in rows], "total": len(rows)}


def create_task_dependency(*, project_id, predecessor_task_id, successor_task_id,
                           dependency_type="FS", lag_days=0):
    project_id = _uuid(project_id, "project_id")
    predecessor_task_id = _uuid(predecessor_task_id, "predecessor_task_id")
    successor_task_id = _uuid(successor_task_id, "successor_task_id")
    if dependency_type not in DEPENDENCY_TYPES:
        raise CRMValidationError("dependency_type must be one of FS, SS, FF or SF.")
    try:
        lag_days = int(lag_days)
    except (ValueError, TypeError):
        raise CRMValidationError("lag_days must be an integer.")
    if not -3650 <= lag_days <= 3650:
        raise CRMValidationError("lag_days must be between -3650 and 3650.")
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT p.organization_id, COUNT(t.id)
               FROM public.projects p
               LEFT JOIN public.project_tasks t
                 ON t.project_id = p.id
                AND t.id IN (%s, %s)
               WHERE p.id = %s
               GROUP BY p.organization_id""",
            [predecessor_task_id, successor_task_id, project_id],
        )
        project = cursor.fetchone()
        if project is None:
            raise CRMNotFound("Project not found.")
        organization_id, task_count = project
        if task_count != 2:
            raise CRMValidationError("Both tasks must belong to the selected project.")
        try:
            cursor.execute(
                """INSERT INTO public.project_task_dependencies
                   (organization_id, project_id, predecessor_task_id, successor_task_id,
                    dependency_type, lag_days)
                   VALUES (%s,%s,%s,%s,%s,%s)
                   RETURNING id, organization_id, project_id, predecessor_task_id,
                             successor_task_id, dependency_type, lag_days, created_at""",
                [organization_id, project_id, predecessor_task_id, successor_task_id,
                 dependency_type, lag_days],
            )
            row = cursor.fetchone()
        except IntegrityError as exc:
            message = str(exc).lower()
            if "cycle" in message or "self" in message:
                raise CRMValidationError("This dependency would create a cycle or a self-reference.") from exc
            raise CRMConflict("This dependency already exists or violates a project constraint.") from exc
    fields = ("id", "organization_id", "project_id", "predecessor_task_id",
              "successor_task_id", "dependency_type", "lag_days", "created_at")
    return dict(zip(fields, row))


def delete_task_dependency(dependency_id):
    dependency_id = _uuid(dependency_id, "dependency_id")
    with connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM public.project_task_dependencies WHERE id = %s RETURNING id",
            [dependency_id],
        )
        row = cursor.fetchone()
    if row is None:
        raise CRMNotFound("Dependency not found.")
    return {"id": row[0], "deleted": True}
