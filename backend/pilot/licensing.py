import json
from uuid import UUID

from django.db import IntegrityError, connection, transaction


class LicensingError(Exception):
    pass


class LicensingConflict(LicensingError):
    pass


def _uuid(value, field):
    try:
        return str(UUID(str(value)))
    except (ValueError, TypeError, AttributeError) as exc:
        raise LicensingError(f"{field} must be a valid UUID.") from exc


def _json(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            return {}
    return value if isinstance(value, dict) else {}


def list_plans():
    with connection.cursor() as cur:
        cur.execute("""SELECT id,code,name,description,is_active,price_monthly_cents,currency,features,limits
                       FROM public.subscription_plans WHERE is_active=true ORDER BY
                       CASE code WHEN 'demo' THEN 1 WHEN 'starter' THEN 2 WHEN 'growth' THEN 3 ELSE 4 END""")
        rows=cur.fetchall()
    fields=("id","code","name","description","is_active","price_monthly_cents","currency","features","limits")
    return [dict(zip(fields,(*row[:7],_json(row[7]),_json(row[8])))) for row in rows]


def _expire_trials(cur):
    cur.execute("""UPDATE public.organization_subscriptions SET status='expired',updated_at=NOW()
                   WHERE status='trialing' AND trial_ends_at IS NOT NULL AND trial_ends_at<=NOW()""")


def list_subscriptions(search="", status=""):
    with connection.cursor() as cur:
        _expire_trials(cur)
        clauses=[]
        params=[]
        if search:
            clauses.append("(o.name ILIKE %s OR o.slug ILIKE %s OR p.name ILIKE %s)")
            params.extend([f"%{search}%",f"%{search}%",f"%{search}%"])
        if status:
            clauses.append("s.status=%s")
            params.append(status)
        where=(" WHERE "+" AND ".join(clauses)) if clauses else ""
        cur.execute("""SELECT s.id,s.organization_id,o.name,o.slug,p.code,p.name,s.status,s.starts_at,
                              s.trial_ends_at,s.current_period_start,s.current_period_end,s.billing_provider,
                              s.created_at,p.limits,p.features
                       FROM public.organization_subscriptions s
                       JOIN public.organizations o ON o.id=s.organization_id
                       JOIN public.subscription_plans p ON p.id=s.plan_id"""+where+
                   " ORDER BY s.created_at DESC LIMIT 200",params)
        rows=cur.fetchall()
    fields=("id","organization_id","organization_name","organization_slug","plan_code","plan_name","status",
            "starts_at","trial_ends_at","current_period_start","current_period_end","billing_provider","created_at")
    return [dict(zip(fields,(*row[:13],))) | {"limits":_json(row[13]),"features":_json(row[14])} for row in rows]


def assign_subscription(organization_id, plan_code, created_by=None):
    org_id=_uuid(organization_id,"organization_id")
    code=str(plan_code or "").strip().lower()
    if code not in {"starter","demo","growth","growth_enterprise"}:
        raise LicensingError("Unsupported subscription plan.")
    actor=_uuid(created_by,"created_by") if created_by else None
    try:
        with transaction.atomic():
            with connection.cursor() as cur:
                cur.execute("SELECT status FROM public.organizations WHERE id=%s FOR UPDATE",[org_id])
                org=cur.fetchone()
                if not org:
                    raise LicensingError("Organization not found.")
                if org[0]!="active":
                    raise LicensingError("Only active organizations can receive a subscription.")
                _expire_trials(cur)
                cur.execute("SELECT id,limits FROM public.subscription_plans WHERE code=%s AND is_active=true",[code])
                plan=cur.fetchone()
                if not plan:
                    raise LicensingError("Subscription plan is not active.")
                cur.execute("""SELECT id FROM public.organization_subscriptions
                               WHERE organization_id=%s AND status IN ('trialing','active','past_due')
                               FOR UPDATE""",[org_id])
                if cur.fetchone():
                    raise LicensingConflict("This organization already has a current subscription.")
                limits=_json(plan[1])
                trial_days=int(limits.get("trial_days",0) or 0) if code=="demo" else 0
                state="trialing" if trial_days>0 else "active"
                cur.execute("""INSERT INTO public.organization_subscriptions
                               (organization_id,plan_id,status,starts_at,trial_ends_at,current_period_start,current_period_end,created_by,billing_provider)
                               VALUES(%s,%s,%s,NOW(),CASE WHEN %s>0 THEN NOW()+(%s*INTERVAL '1 day') ELSE NULL END,
                                      NOW(),CASE WHEN %s>0 THEN NOW()+(%s*INTERVAL '1 day') ELSE NULL END,%s,'manual')
                               RETURNING id,organization_id,status,starts_at,trial_ends_at""",
                            [org_id,plan[0],state,trial_days,trial_days,trial_days,trial_days,actor])
                row=cur.fetchone()
    except IntegrityError as exc:
        raise LicensingConflict("A current subscription already exists for this organization.") from exc
    return dict(zip(("id","organization_id","status","starts_at","trial_ends_at"),row))


def update_subscription(subscription_id, status):
    sub_id=_uuid(subscription_id,"subscription_id")
    if status not in {"active","past_due","canceled","expired"}:
        raise LicensingError("Unsupported subscription status.")
    with connection.cursor() as cur:
        cur.execute("""UPDATE public.organization_subscriptions SET status=%s,
                       canceled_at=CASE WHEN %s='canceled' THEN NOW() ELSE canceled_at END,
                       updated_at=NOW() WHERE id=%s
                       RETURNING id,organization_id,status,trial_ends_at,current_period_end""",
                    [status,status,sub_id])
        row=cur.fetchone()
    if not row:
        raise LicensingError("Subscription not found.")
    return dict(zip(("id","organization_id","status","trial_ends_at","current_period_end"),row))


def client_subscription(user_id, organization_id):
    uid=_uuid(user_id,"user_id")
    org_id=_uuid(organization_id,"organization_id")
    with connection.cursor() as cur:
        cur.execute("""SELECT o.name FROM public.organizations o
                       JOIN public.organization_memberships m ON m.organization_id=o.id
                       WHERE o.id=%s AND o.status='active' AND m.user_id=%s""",[org_id,uid])
        org=cur.fetchone()
        if not org:
            raise LicensingError("Organization membership is required.")
        _expire_trials(cur)
        cur.execute("""SELECT p.code,p.name,s.status,s.starts_at,s.trial_ends_at,s.current_period_end,
                              s.billing_provider,p.limits,p.features
                       FROM public.organization_subscriptions s
                       JOIN public.subscription_plans p ON p.id=s.plan_id
                       WHERE s.organization_id=%s AND s.status IN ('trialing','active','past_due')
                       ORDER BY s.created_at DESC LIMIT 1""",[org_id])
        row=cur.fetchone()
    if not row:
        return {"organization_name":org[0],"subscription":None}
    return {"organization_name":org[0],"subscription":{
        "plan_code":row[0],"plan_name":row[1],"status":row[2],"starts_at":row[3],
        "trial_ends_at":row[4],"current_period_end":row[5],"billing_provider":row[6],
        "limits":_json(row[7]),"features":_json(row[8])
    }}
