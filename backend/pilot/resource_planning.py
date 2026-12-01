from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from uuid import UUID
from django.db import connection


class ResourcePlanningError(Exception):
    pass


def _uuid(value,field):
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise ResourcePlanningError(f"{field} must be a valid UUID.") from exc


def _date(value,field):
    try:return value if isinstance(value,date) else date.fromisoformat(str(value))
    except (ValueError,TypeError) as exc:raise ResourcePlanningError(f"{field} must use YYYY-MM-DD.") from exc


def list_resource_capacities(organization_id):
    oid=_uuid(organization_id,"organization_id")
    with connection.cursor() as cur:
        cur.execute("SELECT status FROM public.organizations WHERE id=%s",[oid])
        org=cur.fetchone()
        if not org:raise ResourcePlanningError("Organization not found.")
        if org[0]!="active":raise ResourcePlanningError("Organization is not active.")
        cur.execute("""SELECT m.user_id,u.email,c.daily_capacity_hours,c.effective_from,c.effective_to,c.notes
                       FROM public.organization_memberships m JOIN auth.users u ON u.id=m.user_id
                       LEFT JOIN public.organization_member_capacities c
                         ON c.organization_id=m.organization_id AND c.user_id=m.user_id
                       WHERE m.organization_id=%s ORDER BY u.email""",[oid])
        rows=cur.fetchall()
    return {"items":[dict(zip(("user_id","email","daily_capacity_hours","effective_from","effective_to","notes"),
                     (r[0],r[1],r[2] if r[2] is not None else Decimal("8.00"),r[3],r[4],r[5] or ""))) for r in rows]}


def set_resource_capacity(organization_id,user_id,daily_capacity_hours,effective_from=None,effective_to=None,notes=""):
    oid=_uuid(organization_id,"organization_id");uid=_uuid(user_id,"user_id")
    try:hours=Decimal(str(daily_capacity_hours))
    except (InvalidOperation,TypeError,ValueError) as exc:raise ResourcePlanningError("daily_capacity_hours must be numeric.") from exc
    if not hours.is_finite() or hours<=0 or hours>24 or hours.as_tuple().exponent < -2:
        raise ResourcePlanningError("daily_capacity_hours must be between 0.01 and 24.00.")
    start=_date(effective_from or date.today(),"effective_from")
    end=_date(effective_to,"effective_to") if effective_to else None
    if end and end<start:raise ResourcePlanningError("effective_to cannot precede effective_from.")
    clean_notes=" ".join(str(notes or "").split())
    if len(clean_notes)>500:raise ResourcePlanningError("notes is too long.")
    with connection.cursor() as cur:
        cur.execute("SELECT 1 FROM public.organization_memberships WHERE organization_id=%s AND user_id=%s",[oid,uid])
        if not cur.fetchone():raise ResourcePlanningError("Resource must be a member of this organization.")
        cur.execute("""INSERT INTO public.organization_member_capacities
                       (organization_id,user_id,daily_capacity_hours,effective_from,effective_to,notes)
                       VALUES(%s,%s,%s,%s,%s,%s)
                       ON CONFLICT(organization_id,user_id) DO UPDATE SET
                       daily_capacity_hours=excluded.daily_capacity_hours,effective_from=excluded.effective_from,
                       effective_to=excluded.effective_to,notes=excluded.notes,updated_at=NOW()
                       RETURNING id,organization_id,user_id,daily_capacity_hours,effective_from,effective_to,notes""",
                    [oid,uid,hours,start,end,clean_notes])
        row=cur.fetchone()
    return dict(zip(("id","organization_id","user_id","daily_capacity_hours","effective_from","effective_to","notes"),row))


def resource_load(organization_id,start_date,end_date):
    oid=_uuid(organization_id,"organization_id");start=_date(start_date,"start_date");end=_date(end_date,"end_date")
    if end<start or (end-start).days>366:raise ResourcePlanningError("The resource planning window must be ordered and no longer than 367 calendar days.")
    with connection.cursor() as cur:
        cur.execute("SELECT status FROM public.organizations WHERE id=%s",[oid])
        org=cur.fetchone()
        if not org:raise ResourcePlanningError("Organization not found.")
        if org[0]!="active":raise ResourcePlanningError("Organization is not active.")
        cur.execute("SELECT workdays FROM public.organization_work_calendars WHERE organization_id=%s",[oid])
        calendar=cur.fetchone();workdays=set(calendar[0] if calendar else [1,2,3,4,5])
        cur.execute("SELECT holiday_date FROM public.organization_calendar_holidays WHERE organization_id=%s",[oid])
        holidays={r[0] for r in cur.fetchall()}
        cur.execute("""SELECT t.id,t.title,t.assigned_to,u.email,t.planned_start_at,t.planned_end_at,t.estimated_hours
                       FROM public.project_tasks t JOIN public.projects p ON p.id=t.project_id
                       JOIN public.organization_memberships m ON m.organization_id=p.organization_id AND m.user_id=t.assigned_to
                       JOIN auth.users u ON u.id=t.assigned_to
                       WHERE p.organization_id=%s AND t.assigned_to IS NOT NULL
                         AND (t.planned_start_at IS NULL OR t.planned_end_at IS NULL OR
                              (t.planned_end_at >= %s AND t.planned_start_at <= %s))
                       ORDER BY u.email,t.planned_start_at""",[oid,start,end])
        tasks=cur.fetchall()
        cur.execute("""SELECT user_id,daily_capacity_hours,effective_from,effective_to
                       FROM public.organization_member_capacities WHERE organization_id=%s""",[oid])
        capacities={str(r[0]):r[1:] for r in cur.fetchall()}
    load={}
    task_details=[]
    unplanned=[]
    for tid,title,uid,email,planned_start,planned_end,estimated in tasks:
        uid=str(uid)
        if estimated is None or planned_start is None or planned_end is None:
            unplanned.append({"task_id":str(tid),"title":title,"email":email,
                              "reason":"estimated_hours missing" if estimated is None else "planned dates missing"})
            continue
        days=[];d=planned_start
        while d<=planned_end:
            if d.isoweekday() in workdays and d not in holidays:days.append(d)
            d+=timedelta(days=1)
        if not days:continue
        per_day=Decimal(str(estimated))/Decimal(len(days))
        for day in days:
            if start<=day<=end:
                key=(uid,day);load[key]=load.get(key,Decimal("0"))+per_day
        task_details.append({"task_id":str(tid),"title":title,"user_id":uid,"email":email,
                             "planned_start_at":planned_start,"planned_end_at":planned_end,
                             "estimated_hours":estimated,"hours_per_workday":per_day})
    resources={}
    for (uid,day),hours in load.items():
        email=next((x["email"] for x in task_details if x["user_id"]==uid),"")
        cap=capacities.get(uid)
        capacity=Decimal(str(cap[0])) if cap and cap[1]<=day and (cap[2] is None or cap[2]>=day) else Decimal("8.00")
        item=resources.setdefault(uid,{"user_id":uid,"email":email,"days":[],"overloaded_days":0})
        overloaded=hours>capacity
        item["days"].append({"date":day,"planned_hours":hours,"capacity_hours":capacity,"overloaded":overloaded})
        if overloaded:item["overloaded_days"]+=1
    return {"organization_id":oid,"period":{"start_date":start,"end_date":end},
            "resources":list(resources.values()),"unplanned_tasks":unplanned}
