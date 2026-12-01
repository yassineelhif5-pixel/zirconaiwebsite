from datetime import date
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from django.db import IntegrityError, connection, transaction


class CalendarError(Exception):
    pass


def _org_uuid(value):
    try:return str(UUID(str(value)))
    except (ValueError,TypeError,AttributeError) as exc:raise CalendarError("organization_id must be a valid UUID.") from exc


def _calendar_exists(org_id):
    with connection.cursor() as cur:
        cur.execute("SELECT id FROM public.organization_work_calendars WHERE organization_id=%s",[org_id])
        row=cur.fetchone()
    if row:return row[0]
    with connection.cursor() as cur:
        cur.execute("SELECT status FROM public.organizations WHERE id=%s",[org_id])
        org=cur.fetchone()
    if not org:raise CalendarError("Organization not found.")
    if org[0]!="active":raise CalendarError("Calendar settings require an active organization.")
    with connection.cursor() as cur:
        cur.execute("""INSERT INTO public.organization_work_calendars(organization_id)
                       VALUES(%s) RETURNING id""",[org_id])
        return cur.fetchone()[0]


def get_calendar(organization_id):
    oid=_org_uuid(organization_id)
    with connection.cursor() as cur:
        cur.execute("SELECT status FROM public.organizations WHERE id=%s",[oid])
        org=cur.fetchone()
        if not org:raise CalendarError("Organization not found.")
        if org[0]!="active":raise CalendarError("Calendar settings require an active organization.")
        cur.execute("SELECT id,organization_id,name,timezone,workdays,created_at,updated_at FROM public.organization_work_calendars WHERE organization_id=%s",[oid])
        row=cur.fetchone()
        if not row:
            return {"calendar":{"id":None,"organization_id":oid,"name":"Calendrier standard","timezone":"Europe/Paris","workdays":[1,2,3,4,5],"created_at":None,"updated_at":None},"holidays":[]}
        cur.execute("""SELECT id,holiday_date,name FROM public.organization_calendar_holidays
                       WHERE calendar_id=%s ORDER BY holiday_date""",[row[0]])
        holidays=cur.fetchall()
    return {"calendar":dict(zip(("id","organization_id","name","timezone","workdays","created_at","updated_at"),row)),
            "holidays":[dict(zip(("id","holiday_date","name"),item)) for item in holidays]}


def update_calendar(organization_id, *, name, timezone, workdays):
    oid=_org_uuid(organization_id)
    clean_name=" ".join(str(name or "").split())
    if not clean_name or len(clean_name)>120:raise CalendarError("Calendar name must contain 1 to 120 characters.")
    if not isinstance(timezone,str) or len(timezone)>80:raise CalendarError("A valid IANA timezone is required.")
    try:ZoneInfo(timezone)
    except (ZoneInfoNotFoundError,ValueError):raise CalendarError("A valid IANA timezone is required.")
    if not isinstance(workdays,list) or not workdays or len(workdays)>7 or any(type(day) is not int or day not in range(1,8) for day in workdays) or len(set(workdays))!=len(workdays):
        raise CalendarError("workdays must be a unique list of ISO weekdays from 1 (Monday) to 7 (Sunday).")
    calendar_id=_calendar_exists(oid)
    with connection.cursor() as cur:
        cur.execute("""UPDATE public.organization_work_calendars SET name=%s,timezone=%s,workdays=%s,updated_at=NOW()
                       WHERE id=%s RETURNING id,organization_id,name,timezone,workdays,created_at,updated_at""",
                    [clean_name,timezone,workdays,calendar_id])
        row=cur.fetchone()
    return dict(zip(("id","organization_id","name","timezone","workdays","created_at","updated_at"),row))


def add_holiday(organization_id, *, holiday_date, name):
    oid=_org_uuid(organization_id)
    try:day=date.fromisoformat(str(holiday_date))
    except (ValueError,TypeError) as exc:raise CalendarError("holiday_date must use YYYY-MM-DD.") from exc
    clean_name=" ".join(str(name or "").split())
    if not clean_name or len(clean_name)>160:raise CalendarError("Holiday name must contain 1 to 160 characters.")
    calendar_id=_calendar_exists(oid)
    try:
        with connection.cursor() as cur:
            cur.execute("""INSERT INTO public.organization_calendar_holidays(calendar_id,organization_id,holiday_date,name)
                           VALUES(%s,%s,%s,%s) RETURNING id,holiday_date,name""",[calendar_id,oid,day,clean_name])
            row=cur.fetchone()
    except IntegrityError as exc:raise CalendarError("A holiday already exists on this date.") from exc
    return dict(zip(("id","holiday_date","name"),row))


def remove_holiday(holiday_id):
    try:hid=str(UUID(str(holiday_id)))
    except (ValueError,TypeError,AttributeError) as exc:raise CalendarError("holiday_id must be a valid UUID.") from exc
    with connection.cursor() as cur:
        cur.execute("DELETE FROM public.organization_calendar_holidays WHERE id=%s RETURNING id",[hid])
        row=cur.fetchone()
    if not row:raise CalendarError("Holiday not found.")
    return {"id":row[0],"deleted":True}
