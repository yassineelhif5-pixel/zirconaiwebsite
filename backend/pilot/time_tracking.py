from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID

from django.db import IntegrityError, connection, transaction


class TimeTrackingError(Exception):
    pass


def _uuid(value, field):
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise TimeTrackingError(f"{field} must be a valid UUID.") from exc


def _hours(value):
    try:amount=Decimal(str(value))
    except (InvalidOperation,TypeError,ValueError) as exc:raise TimeTrackingError("hours must be a decimal number.") from exc
    if not amount.is_finite() or amount<=0 or amount>24 or amount.as_tuple().exponent < -2:
        raise TimeTrackingError("hours must be between 0.01 and 24.00, with at most two decimals.")
    return amount


def _rate(value):
    if value in (None,""):return None
    try:amount=Decimal(str(value))
    except (InvalidOperation,TypeError,ValueError) as exc:raise TimeTrackingError("hourly_rate must be a decimal number.") from exc
    if not amount.is_finite() or amount<0 or amount>99999999 or amount.as_tuple().exponent < -2:
        raise TimeTrackingError("hourly_rate must be between 0 and 99999999.99.")
    return amount


def _date(value):
    if isinstance(value,date):return value
    try:return date.fromisoformat(str(value))
    except (ValueError,TypeError) as exc:raise TimeTrackingError("entry_date must use YYYY-MM-DD.") from exc


def list_time_entries(project_id):
    pid=_uuid(project_id,"project_id")
    with connection.cursor() as cur:
        cur.execute("SELECT id,organization_id FROM public.projects WHERE id=%s",[pid])
        if not cur.fetchone():raise TimeTrackingError("Project not found.")
        cur.execute("""SELECT te.id,te.organization_id,te.project_id,te.task_id,te.user_id,u.email,
                              te.entry_date,te.hours,te.description,te.billable,te.hourly_rate,te.cost_amount,te.created_at
                       FROM public.project_time_entries te LEFT JOIN auth.users u ON u.id=te.user_id
                       WHERE te.project_id=%s ORDER BY te.entry_date DESC,te.created_at DESC LIMIT 500""",[pid])
        rows=cur.fetchall()
    fields=("id","organization_id","project_id","task_id","user_id","email","entry_date","hours","description","billable","hourly_rate","cost_amount","created_at")
    return [dict(zip(fields,row)) for row in rows]


def create_time_entry(*, organization_id,project_id,task_id=None,user_id,entry_date,hours,description="",billable=True,hourly_rate=None):
    oid=_uuid(organization_id,"organization_id");pid=_uuid(project_id,"project_id");uid=_uuid(user_id,"user_id")
    tid=_uuid(task_id,"task_id") if task_id else None
    day=_date(entry_date);amount=_hours(hours);rate=_rate(hourly_rate)
    desc=" ".join(str(description or "").split())
    if len(desc)>2000:raise TimeTrackingError("description is too long.")
    if not isinstance(billable,bool):raise TimeTrackingError("billable must be a boolean.")
    with connection.cursor() as cur:
        cur.execute("""SELECT 1 FROM public.projects p JOIN public.organizations o ON o.id=p.organization_id AND o.status='active'
                       WHERE p.id=%s AND p.organization_id=%s""",[pid,oid])
        if not cur.fetchone():raise TimeTrackingError("Project does not belong to an active organization.")
        cur.execute("""SELECT 1 FROM public.organization_memberships WHERE organization_id=%s AND user_id=%s""",[oid,uid])
        if not cur.fetchone():raise TimeTrackingError("The time-entry user must be a member of the organization.")
        if tid:
            cur.execute("SELECT 1 FROM public.project_tasks WHERE id=%s AND project_id=%s",[tid,pid])
            if not cur.fetchone():raise TimeTrackingError("Task does not belong to this project.")
        cur.execute("""INSERT INTO public.project_time_entries
                       (organization_id,project_id,task_id,user_id,entry_date,hours,description,billable,hourly_rate)
                       VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
                       RETURNING id,organization_id,project_id,task_id,user_id,entry_date,hours,description,billable,hourly_rate,cost_amount,created_at""",
                    [oid,pid,tid,uid,day,amount,desc,billable,rate])
        row=cur.fetchone()
    fields=("id","organization_id","project_id","task_id","user_id","entry_date","hours","description","billable","hourly_rate","cost_amount","created_at")
    return dict(zip(fields,row))


def update_time_entry(entry_id, **changes):
    eid=_uuid(entry_id,"entry_id")
    allowed={"entry_date","hours","description","billable","hourly_rate"}
    if not changes or set(changes)-allowed:raise TimeTrackingError("Unsupported or empty time-entry update.")
    normalized={}
    if "entry_date" in changes:normalized["entry_date"]=_date(changes["entry_date"])
    if "hours" in changes:normalized["hours"]=_hours(changes["hours"])
    if "description" in changes:
        value=" ".join(str(changes["description"] or "").split())
        if len(value)>2000:raise TimeTrackingError("description is too long.")
        normalized["description"]=value
    if "billable" in changes:
        if not isinstance(changes["billable"],bool):raise TimeTrackingError("billable must be a boolean.")
        normalized["billable"]=changes["billable"]
    if "hourly_rate" in changes:normalized["hourly_rate"]=_rate(changes["hourly_rate"])
    assignments=", ".join(f"{key}=%s" for key in normalized)
    params=list(normalized.values())+[eid]
    with connection.cursor() as cur:
        cur.execute(f"""UPDATE public.project_time_entries SET {assignments},updated_at=NOW()
                        WHERE id=%s RETURNING id,organization_id,project_id,task_id,user_id,entry_date,hours,
                        description,billable,hourly_rate,cost_amount,created_at""",params)
        row=cur.fetchone()
    if not row:raise TimeTrackingError("Time entry not found.")
    return dict(zip(("id","organization_id","project_id","task_id","user_id","entry_date","hours","description","billable","hourly_rate","cost_amount","created_at"),row))


def delete_time_entry(entry_id):
    eid=_uuid(entry_id,"entry_id")
    with connection.cursor() as cur:
        cur.execute("DELETE FROM public.project_time_entries WHERE id=%s RETURNING id",[eid])
        row=cur.fetchone()
    if not row:raise TimeTrackingError("Time entry not found.")
    return {"id":row[0],"deleted":True}


def project_financials(project_id):
    pid=_uuid(project_id,"project_id")
    with connection.cursor() as cur:
        cur.execute("SELECT organization_id FROM public.projects WHERE id=%s",[pid])
        project=cur.fetchone()
        if not project:raise TimeTrackingError("Project not found.")
        cur.execute("SELECT planned_amount,currency,notes FROM public.project_budgets WHERE project_id=%s",[pid])
        budget=cur.fetchone()
        cur.execute("""SELECT COALESCE(SUM(hours),0),COALESCE(SUM(cost_amount),0),
                              COALESCE(SUM(hours) FILTER (WHERE billable),0),
                              COALESCE(SUM(hours) FILTER (WHERE NOT billable),0),
                              COALESCE(SUM(hours) FILTER (WHERE hourly_rate IS NULL),0)
                       FROM public.project_time_entries WHERE project_id=%s""",[pid])
        totals=cur.fetchone()
    planned=budget[0] if budget else None
    cost=totals[1] or Decimal("0")
    unpriced=totals[4]
    cost_complete=(unpriced==0)
    return {"project_id":pid,"organization_id":str(project[0]),
            "budget":{"planned_amount":planned,"currency":budget[1] if budget else "EUR","notes":budget[2] if budget else ""},
            "actuals":{"tracked_hours":totals[0],"cost_amount":cost if cost_complete else None,
                       "billable_hours":totals[2],"non_billable_hours":totals[3],
                       "unpriced_hours":unpriced,"cost_complete":cost_complete},
            "budget_remaining":(planned-cost) if planned is not None and cost_complete else None,
            "budget_consumption_percent":round(float(cost/planned*100),2) if planned not in (None,0) and cost_complete else None}


def set_project_budget(*,project_id,planned_amount,notes="",updated_by=None):
    pid=_uuid(project_id,"project_id")
    try:amount=Decimal(str(planned_amount))
    except (InvalidOperation,TypeError,ValueError) as exc:raise TimeTrackingError("planned_amount must be a decimal number.") from exc
    if not amount.is_finite() or amount<0 or amount>999999999999 or amount.as_tuple().exponent < -2:
        raise TimeTrackingError("planned_amount must be non-negative with at most two decimals.")
    note=" ".join(str(notes or "").split())
    if len(note)>2000:raise TimeTrackingError("notes is too long.")
    actor=_uuid(updated_by,"updated_by") if updated_by else None
    with connection.cursor() as cur:
        cur.execute("SELECT organization_id FROM public.projects WHERE id=%s",[pid])
        project=cur.fetchone()
        if not project:raise TimeTrackingError("Project not found.")
        cur.execute("""INSERT INTO public.project_budgets(organization_id,project_id,planned_amount,notes,updated_by)
                       VALUES(%s,%s,%s,%s,%s)
                       ON CONFLICT(project_id) DO UPDATE SET planned_amount=excluded.planned_amount,
                       notes=excluded.notes,updated_by=excluded.updated_by,updated_at=NOW()
                       RETURNING id,organization_id,project_id,planned_amount,currency,notes,updated_at""",
                    [project[0],pid,amount,note,actor])
        row=cur.fetchone()
    return dict(zip(("id","organization_id","project_id","planned_amount","currency","notes","updated_at"),row))
