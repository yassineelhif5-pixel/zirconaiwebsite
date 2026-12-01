from uuid import UUID
from django.db import connection


class NotificationError(Exception):
    pass


def _uuid(value,field):
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise NotificationError(f"{field} must be a valid UUID.") from exc


def notify_organization_roles(organization_id,roles,*,exclude_user_id=None,event_type,title,body,resource_type,resource_id=None):
    oid=_uuid(organization_id,"organization_id")
    excluded=_uuid(exclude_user_id,"exclude_user_id") if exclude_user_id else None
    resource=_uuid(resource_id,"resource_id") if resource_id else None
    if event_type not in {"project_comment","service_request_created","deliverable_submitted","deliverable_reviewed"}:
        raise NotificationError("Unsupported notification event.")
    if resource_type not in {"project","service_request","deliverable"}:
        raise NotificationError("Unsupported notification resource.")
    clean_title=" ".join(str(title or "").split())[:200]
    clean_body=" ".join(str(body or "").split())[:1000]
    if not clean_title:raise NotificationError("Notification title is required.")
    with connection.cursor() as cur:
        cur.execute("""SELECT user_id FROM public.organization_memberships
                       WHERE organization_id=%s AND role=ANY(%s) AND (%s::uuid IS NULL OR user_id<>%s::uuid)""",
                    [oid,list(roles),excluded,excluded])
        recipients=[row[0] for row in cur.fetchall()]
        if recipients:
            cur.executemany("""INSERT INTO public.user_notifications
                               (organization_id,user_id,event_type,title,body,resource_type,resource_id)
                               VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                            [(oid,uid,event_type,clean_title,clean_body,resource_type,resource) for uid in recipients])
    return len(recipients)


def list_notifications(user_id,organization_id,limit=50):
    uid=_uuid(user_id,"user_id");oid=_uuid(organization_id,"organization_id")
    try:limit=max(1,min(100,int(limit)))
    except (ValueError,TypeError):limit=50
    with connection.cursor() as cur:
        cur.execute("""SELECT 1 FROM public.organization_memberships m JOIN public.organizations o ON o.id=m.organization_id
                       WHERE m.organization_id=%s AND m.user_id=%s AND o.status='active'""",[oid,uid])
        if not cur.fetchone():raise NotificationError("Organization membership is required.")
        cur.execute("""SELECT id,event_type,title,body,resource_type,resource_id,read_at,created_at
                       FROM public.user_notifications WHERE organization_id=%s AND user_id=%s
                       ORDER BY created_at DESC LIMIT %s""",[oid,uid,limit])
        rows=cur.fetchall()
        cur.execute("""SELECT COUNT(*) FROM public.user_notifications
                       WHERE organization_id=%s AND user_id=%s AND read_at IS NULL""",[oid,uid])
        unread=cur.fetchone()[0]
    fields=("id","event_type","title","body","resource_type","resource_id","read_at","created_at")
    return {"items":[dict(zip(fields,row)) for row in rows],"unread_count":unread}


def mark_notification_read(user_id,organization_id,notification_id):
    uid=_uuid(user_id,"user_id");oid=_uuid(organization_id,"organization_id");nid=_uuid(notification_id,"notification_id")
    with connection.cursor() as cur:
        cur.execute("""UPDATE public.user_notifications SET read_at=COALESCE(read_at,NOW())
                       WHERE id=%s AND organization_id=%s AND user_id=%s
                       RETURNING id,read_at""",[nid,oid,uid])
        row=cur.fetchone()
    if not row:raise NotificationError("Notification not found.")
    return {"id":row[0],"read_at":row[1]}


def mark_all_notifications_read(user_id,organization_id):
    uid=_uuid(user_id,"user_id");oid=_uuid(organization_id,"organization_id")
    with connection.cursor() as cur:
        cur.execute("""UPDATE public.user_notifications SET read_at=NOW()
                       WHERE organization_id=%s AND user_id=%s AND read_at IS NULL""",[oid,uid])
        count=cur.rowcount
    return {"updated":count}
