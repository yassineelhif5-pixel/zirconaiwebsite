from datetime import date
from uuid import UUID
from django.db import connection, IntegrityError


class RiskRegisterError(Exception):
    pass


def _uuid(value,field):
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise RiskRegisterError(f"{field} must be a valid UUID.") from exc


def _clean(value,field,limit,required=False):
    clean=" ".join(str(value or "").split())
    if required and not clean:raise RiskRegisterError(f"{field} is required.")
    if len(clean)>limit:raise RiskRegisterError(f"{field} is too long.")
    return clean


def _date(value):
    if value in (None,""):return None
    try:return date.fromisoformat(str(value))
    except (ValueError,TypeError) as exc:raise RiskRegisterError("due_date must use YYYY-MM-DD.") from exc


def list_project_risks(project_id,item_type=""):
    pid=_uuid(project_id,"project_id")
    if item_type and item_type not in {"risk","issue"}:raise RiskRegisterError("Unsupported item type.")
    with connection.cursor() as cur:
        cur.execute("SELECT organization_id FROM public.projects WHERE id=%s",[pid])
        project=cur.fetchone()
        if not project:raise RiskRegisterError("Project not found.")
        params=[pid];filter_sql=""
        if item_type:filter_sql=" AND item_type=%s";params.append(item_type)
        cur.execute("""SELECT id,organization_id,project_id,item_type,title,description,probability,impact,risk_score,
                              status,mitigation_plan,owner_id,due_date,created_by,created_at,updated_at
                       FROM public.project_risks_issues WHERE project_id=%s"""+filter_sql+" ORDER BY risk_score DESC,created_at DESC",params)
        rows=cur.fetchall()
    fields=("id","organization_id","project_id","item_type","title","description","probability","impact","risk_score",
            "status","mitigation_plan","owner_id","due_date","created_by","created_at","updated_at")
    return [dict(zip(fields,row)) for row in rows]


def create_project_risk(*,organization_id,project_id,item_type,title,description="",probability=3,impact=3,status="open",mitigation_plan="",owner_id=None,due_date=None,created_by=None):
    oid=_uuid(organization_id,"organization_id");pid=_uuid(project_id,"project_id")
    if item_type not in {"risk","issue"}:raise RiskRegisterError("item_type must be risk or issue.")
    if status not in {"open","in_progress","mitigated","accepted","closed"}:raise RiskRegisterError("Unsupported status.")
    try:p=int(probability);i=int(impact)
    except (ValueError,TypeError) as exc:raise RiskRegisterError("Probability and impact must be integers from 1 to 5.") from exc
    if p not in range(1,6) or i not in range(1,6):raise RiskRegisterError("Probability and impact must be integers from 1 to 5.")
    owner=_uuid(owner_id,"owner_id") if owner_id else None
    actor=_uuid(created_by,"created_by") if created_by else None
    day=_date(due_date)
    clean_title=_clean(title,"title",200,True);desc=_clean(description,"description",5000);plan=_clean(mitigation_plan,"mitigation_plan",3000)
    with connection.cursor() as cur:
        cur.execute("SELECT 1 FROM public.projects p JOIN public.organizations o ON o.id=p.organization_id AND o.status='active' WHERE p.id=%s AND p.organization_id=%s",[pid,oid])
        if not cur.fetchone():raise RiskRegisterError("Project does not belong to an active organization.")
        if owner:
            cur.execute("SELECT 1 FROM public.organization_memberships WHERE organization_id=%s AND user_id=%s",[oid,owner])
            if not cur.fetchone():raise RiskRegisterError("Owner must be a member of this organization.")
        cur.execute("""INSERT INTO public.project_risks_issues
                       (organization_id,project_id,item_type,title,description,probability,impact,status,mitigation_plan,owner_id,due_date,created_by)
                       VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                       RETURNING id,organization_id,project_id,item_type,title,description,probability,impact,risk_score,status,mitigation_plan,owner_id,due_date,created_at""",
                    [oid,pid,item_type,clean_title,desc,p,i,status,plan,owner,day,actor])
        row=cur.fetchone()
    return dict(zip(("id","organization_id","project_id","item_type","title","description","probability","impact","risk_score","status","mitigation_plan","owner_id","due_date","created_at"),row))


def update_project_risk(item_id,**changes):
    rid=_uuid(item_id,"item_id")
    allowed={"title","description","probability","impact","status","mitigation_plan","owner_id","due_date"}
    if not changes or set(changes)-allowed:raise RiskRegisterError("No supported risk fields were provided.")
    values={}
    if "title" in changes:values["title"]=_clean(changes["title"],"title",200,True)
    if "description" in changes:values["description"]=_clean(changes["description"],"description",5000)
    if "mitigation_plan" in changes:values["mitigation_plan"]=_clean(changes["mitigation_plan"],"mitigation_plan",3000)
    if "status" in changes:
        if changes["status"] not in {"open","in_progress","mitigated","accepted","closed"}:raise RiskRegisterError("Unsupported status.")
        values["status"]=changes["status"]
    if "probability" in changes or "impact" in changes:
        with connection.cursor() as cur:
            cur.execute("SELECT probability,impact FROM public.project_risks_issues WHERE id=%s",[rid]);row=cur.fetchone()
        if not row:raise RiskRegisterError("Risk or issue not found.")
        p=int(changes.get("probability",row[0]));i=int(changes.get("impact",row[1]))
        if p not in range(1,6) or i not in range(1,6):raise RiskRegisterError("Probability and impact must be integers from 1 to 5.")
        if "probability" in changes:values["probability"]=p
        if "impact" in changes:values["impact"]=i
    if "owner_id" in changes:values["owner_id"]=_uuid(changes["owner_id"],"owner_id") if changes["owner_id"] else None
    if "due_date" in changes:values["due_date"]=_date(changes["due_date"])
    if not values:raise RiskRegisterError("No supported risk fields were provided.")
    assignments=", ".join(f"{key}=%s" for key in values)
    with connection.cursor() as cur:
        cur.execute("""SELECT organization_id FROM public.project_risks_issues WHERE id=%s""",[rid]);existing=cur.fetchone()
        if not existing:raise RiskRegisterError("Risk or issue not found.")
        if values.get("owner_id"):
            cur.execute("SELECT 1 FROM public.organization_memberships WHERE organization_id=%s AND user_id=%s",[existing[0],values["owner_id"]])
            if not cur.fetchone():raise RiskRegisterError("Owner must be a member of this organization.")
        cur.execute(f"""UPDATE public.project_risks_issues SET {assignments},updated_at=NOW()
                        WHERE id=%s RETURNING id,organization_id,project_id,item_type,title,description,probability,impact,risk_score,status,mitigation_plan,owner_id,due_date,updated_at""",
                    list(values.values())+[rid])
        row=cur.fetchone()
    return dict(zip(("id","organization_id","project_id","item_type","title","description","probability","impact","risk_score","status","mitigation_plan","owner_id","due_date","updated_at"),row))


def delete_project_risk(item_id):
    rid=_uuid(item_id,"item_id")
    with connection.cursor() as cur:
        cur.execute("DELETE FROM public.project_risks_issues WHERE id=%s RETURNING id",[rid]);row=cur.fetchone()
    if not row:raise RiskRegisterError("Risk or issue not found.")
    return {"id":row[0],"deleted":True}
