from uuid import UUID
from django.db import connection


class ReportingError(Exception):
    pass


def _org_id(value):
    if not value:return None
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise ReportingError("organization_id must be a valid UUID.") from exc


def platform_overview():
    with connection.cursor() as cur:
        cur.execute("""SELECT
            (SELECT COUNT(*) FROM public.organizations WHERE status='active'),
            (SELECT COUNT(*) FROM public.projects),
            (SELECT COUNT(*) FROM public.project_tasks),
            (SELECT COUNT(*) FROM public.project_tasks WHERE due_at<NOW() AND status NOT IN ('done','cancelled')),
            (SELECT COUNT(*) FROM public.service_requests WHERE status NOT IN ('resolved','closed','cancelled')),
            (SELECT COUNT(*) FROM public.project_deliverables WHERE status='in_review'),
            (SELECT COALESCE(SUM(hours),0) FROM public.project_time_entries),
            (SELECT COALESCE(SUM(cost_amount),0) FROM public.project_time_entries),
            (SELECT COUNT(*) FROM public.project_time_entries WHERE hourly_rate IS NULL)""")
        row=cur.fetchone()
    return dict(zip(("active_organizations","projects","tasks","overdue_tasks","open_service_requests",
                     "deliverables_in_review","tracked_hours","tracked_cost","unpriced_time_entries"),row))


def organization_reports(search=""):
    with connection.cursor() as cur:
        cur.execute("""WITH projects AS (
             SELECT organization_id,COUNT(*)::int project_count FROM public.projects GROUP BY organization_id),
          tasks AS (
             SELECT organization_id,COUNT(*)::int task_count,
                    COUNT(*) FILTER(WHERE status='done')::int completed_tasks,
                    COUNT(*) FILTER(WHERE due_at<NOW() AND status NOT IN ('done','cancelled'))::int overdue_tasks,
                    COALESCE(SUM(estimated_hours),0) estimated_hours,
                    COALESCE(SUM(actual_hours),0) task_actual_hours
             FROM public.project_tasks GROUP BY organization_id),
          time_totals AS (
             SELECT organization_id,COALESCE(SUM(hours),0) tracked_hours,
                    COALESCE(SUM(cost_amount),0) tracked_cost,
                    COUNT(*) FILTER(WHERE hourly_rate IS NULL)::int unpriced_entries
             FROM public.project_time_entries GROUP BY organization_id),
          budgets AS (
             SELECT organization_id,COALESCE(SUM(planned_amount),0) planned_budget
             FROM public.project_budgets GROUP BY organization_id),
          deliverables AS (
             SELECT organization_id,COUNT(*) FILTER(WHERE status='in_review')::int in_review
             FROM public.project_deliverables GROUP BY organization_id),
          requests AS (
             SELECT organization_id,COUNT(*) FILTER(WHERE status NOT IN ('resolved','closed','cancelled'))::int open_requests
             FROM public.service_requests GROUP BY organization_id)
          SELECT o.id,o.name,o.slug,o.status,COALESCE(p.project_count,0),COALESCE(t.task_count,0),
                 COALESCE(t.completed_tasks,0),COALESCE(t.overdue_tasks,0),COALESCE(t.estimated_hours,0),
                 COALESCE(t.task_actual_hours,0),COALESCE(tm.tracked_hours,0),COALESCE(tm.tracked_cost,0),
                 COALESCE(tm.unpriced_entries,0),COALESCE(b.planned_budget,0),COALESCE(d.in_review,0),
                 COALESCE(r.open_requests,0)
          FROM public.organizations o
          LEFT JOIN projects p ON p.organization_id=o.id
          LEFT JOIN tasks t ON t.organization_id=o.id
          LEFT JOIN time_totals tm ON tm.organization_id=o.id
          LEFT JOIN budgets b ON b.organization_id=o.id
          LEFT JOIN deliverables d ON d.organization_id=o.id
          LEFT JOIN requests r ON r.organization_id=o.id
          WHERE (%s='' OR o.name ILIKE %s OR o.slug ILIKE %s)
          ORDER BY o.name LIMIT 500""",[search,f"%{search}%",f"%{search}%"])
        rows=cur.fetchall()
    fields=("organization_id","organization_name","slug","status","projects","tasks","completed_tasks","overdue_tasks",
            "estimated_hours","task_actual_hours","tracked_hours","tracked_cost","unpriced_entries","planned_budget",
            "deliverables_in_review","open_requests")
    return [dict(zip(fields,row)) for row in rows]


def project_reports(organization_id=None,search=""):
    oid=_org_id(organization_id)
    with connection.cursor() as cur:
        cur.execute("""WITH tasks AS (
             SELECT project_id,COUNT(*)::int task_count,
                    COUNT(*) FILTER(WHERE status='done')::int completed_tasks,
                    COUNT(*) FILTER(WHERE due_at<NOW() AND status NOT IN ('done','cancelled'))::int overdue_tasks,
                    COALESCE(SUM(estimated_hours),0) estimated_hours,
                    COALESCE(SUM(actual_hours),0) actual_hours
             FROM public.project_tasks GROUP BY project_id),
          time_totals AS (
             SELECT project_id,COALESCE(SUM(hours),0) tracked_hours,
                    COALESCE(SUM(cost_amount),0) tracked_cost,
                    COUNT(*) FILTER(WHERE hourly_rate IS NULL)::int unpriced_entries
             FROM public.project_time_entries GROUP BY project_id),
          budgets AS (SELECT project_id,planned_amount FROM public.project_budgets),
          deliverables AS (
             SELECT project_id,COUNT(*) FILTER(WHERE status='in_review')::int in_review
             FROM public.project_deliverables GROUP BY project_id)
          SELECT p.id,p.organization_id,o.name,p.code,p.name,p.status,p.lifecycle_stage,
                 COALESCE(t.task_count,0),COALESCE(t.completed_tasks,0),COALESCE(t.overdue_tasks,0),
                 COALESCE(t.estimated_hours,0),COALESCE(t.actual_hours,0),
                 COALESCE(tm.tracked_hours,0),COALESCE(tm.tracked_cost,0),COALESCE(tm.unpriced_entries,0),
                 b.planned_amount,COALESCE(d.in_review,0)
          FROM public.projects p JOIN public.organizations o ON o.id=p.organization_id
          LEFT JOIN tasks t ON t.project_id=p.id
          LEFT JOIN time_totals tm ON tm.project_id=p.id
          LEFT JOIN budgets b ON b.project_id=p.id
          LEFT JOIN deliverables d ON d.project_id=p.id
          WHERE (%s::uuid IS NULL OR p.organization_id=%s::uuid)
            AND (%s='' OR p.name ILIKE %s OR p.code ILIKE %s)
          ORDER BY o.name,p.name LIMIT 1000""",[oid,oid,search,f"%{search}%",f"%{search}%"])
        rows=cur.fetchall()
    fields=("project_id","organization_id","organization_name","code","project_name","status","lifecycle_stage",
            "tasks","completed_tasks","overdue_tasks","estimated_hours","task_actual_hours","tracked_hours",
            "tracked_cost","unpriced_entries","planned_budget","deliverables_in_review")
    return [dict(zip(fields,row)) for row in rows]
