from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID

from django.db import IntegrityError, connection, transaction


CONTACT_STATUSES = {"lead", "prospect", "customer", "inactive"}
OPPORTUNITY_STAGES = {"qualification", "discovery", "proposal", "negotiation", "won", "lost"}
CURRENCIES = {"EUR", "USD", "GBP", "TND", "CHF"}


class CRMError(Exception):
    pass


class CRMNotFound(CRMError):
    pass


class CRMConflict(CRMError):
    pass


class CRMValidationError(CRMError):
    pass


def _uuid(value, field):
    try:
        return str(UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        raise CRMValidationError(f"{field} must be a valid UUID.")


def _clean_text(value, field, max_length, *, required=False):
    if value is None:
        if required:
            raise CRMValidationError(f"{field} is required.")
        return None
    if not isinstance(value, str):
        raise CRMValidationError(f"{field} must be a string.")
    value = " ".join(value.split())
    if required and not value:
        raise CRMValidationError(f"{field} is required.")
    if len(value) > max_length:
        raise CRMValidationError(f"{field} must not exceed {max_length} characters.")
    return value or None


def _validate_org(organization_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id FROM public.organizations WHERE id = %s AND status = 'active'",
            [organization_id],
        )
        if cursor.fetchone() is None:
            raise CRMValidationError("The organization does not exist or is not active.")


def _validate_owner(owner_id):
    if owner_id is None:
        return None
    owner_id = _uuid(owner_id, "owner_id")
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM auth.users WHERE id = %s", [owner_id])
        if cursor.fetchone() is None:
            raise CRMValidationError("The owner must be an existing Supabase Auth user.")
    return owner_id


def _validate_contact_for_org(contact_id, organization_id):
    if contact_id is None:
        return None
    contact_id = _uuid(contact_id, "contact_id")
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT 1 FROM public.crm_contacts WHERE id = %s AND organization_id = %s",
            [contact_id, organization_id],
        )
        if cursor.fetchone() is None:
            raise CRMValidationError("The contact does not belong to the selected organization.")
    return contact_id


def crm_summary():
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM public.crm_contacts")
        contacts = cursor.fetchone()[0]
        cursor.execute(
            """
            SELECT lifecycle_status, COUNT(*)::integer
            FROM public.crm_contacts GROUP BY lifecycle_status
            """
        )
        contact_statuses = dict(cursor.fetchall())
        cursor.execute(
            """
            SELECT stage, COUNT(*)::integer, COALESCE(SUM(amount), 0)
            FROM public.crm_opportunities GROUP BY stage
            """
        )
        rows = cursor.fetchall()
    return {
        "contacts_total": contacts,
        "contacts_by_status": contact_statuses,
        "opportunities_by_stage": {
            stage: {"count": count, "amount": str(amount)}
            for stage, count, amount in rows
        },
        "opportunities_total": sum(row[1] for row in rows),
        "pipeline_amount": str(sum((row[2] or Decimal("0")) for row in rows)),
    }


def list_contacts(*, search="", lifecycle_status="", organization_id=None, limit=25, offset=0):
    clauses, params = [], []
    if search:
        clauses.append("(c.first_name ILIKE %s OR c.last_name ILIKE %s OR c.email ILIKE %s OR c.company_name ILIKE %s)")
        params.extend([f"%{search}%"] * 4)
    if lifecycle_status:
        clauses.append("c.lifecycle_status = %s")
        params.append(lifecycle_status)
    if organization_id:
        clauses.append("c.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    fields = ("id", "organization_id", "company_name", "first_name", "last_name", "email", "phone",
              "lifecycle_status", "source", "owner_id", "created_at", "updated_at")
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT c.id, c.organization_id, c.company_name, c.first_name, c.last_name,
                   c.email, c.phone, c.lifecycle_status, c.source, c.owner_id,
                   c.created_at, c.updated_at
            FROM public.crm_contacts c {where_sql}
            ORDER BY c.created_at DESC LIMIT %s OFFSET %s
            """,
            [*params, limit, offset],
        )
        rows = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM public.crm_contacts c{where_sql}", params)
        total = cursor.fetchone()[0]
    return {"items": [dict(zip(fields, row)) for row in rows], "total": total, "limit": limit, "offset": offset}


def create_contact(*, organization_id, first_name=None, last_name=None, company_name=None,
                   email=None, phone=None, lifecycle_status="lead", source=None, owner_id=None):
    organization_id = _uuid(organization_id, "organization_id")
    _validate_org(organization_id)
    first_name = _clean_text(first_name, "first_name", 120)
    last_name = _clean_text(last_name, "last_name", 120)
    company_name = _clean_text(company_name, "company_name", 200)
    email = _clean_text(email, "email", 254)
    phone = _clean_text(phone, "phone", 40)
    source = _clean_text(source, "source", 100)
    if not (first_name or last_name or company_name or email):
        raise CRMValidationError("Provide at least a name, company or email.")
    if lifecycle_status not in CONTACT_STATUSES:
        raise CRMValidationError("Unsupported contact lifecycle status.")
    if email and ("@" not in email or email.startswith("@") or email.endswith("@")):
        raise CRMValidationError("Email address is invalid.")
    owner_id = _validate_owner(owner_id)
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO public.crm_contacts
              (organization_id, company_name, first_name, last_name, email, phone,
               lifecycle_status, source, owner_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id, organization_id, company_name, first_name, last_name, email,
                      phone, lifecycle_status, source, owner_id, created_at, updated_at
            """,
            [organization_id, company_name, first_name, last_name, email, phone,
             lifecycle_status, source, owner_id],
        )
        row = cursor.fetchone()
    fields = ("id", "organization_id", "company_name", "first_name", "last_name", "email",
              "phone", "lifecycle_status", "source", "owner_id", "created_at", "updated_at")
    return dict(zip(fields, row))


def update_contact(contact_id, **changes):
    contact_id = _uuid(contact_id, "contact_id")
    allowed = {
        "first_name": (120, False), "last_name": (120, False), "company_name": (200, False),
        "email": (254, False), "phone": (40, False), "source": (100, False),
    }
    updates, params = [], []
    for field, (max_length, _) in allowed.items():
        if field in changes:
            value = _clean_text(changes[field], field, max_length)
            if field == "email" and value and ("@" not in value or value.startswith("@") or value.endswith("@")):
                raise CRMValidationError("Email address is invalid.")
            updates.append(f"{field} = %s")
            params.append(value)
    if "lifecycle_status" in changes:
        status = changes["lifecycle_status"]
        if not isinstance(status, str) or status not in CONTACT_STATUSES:
            raise CRMValidationError("Unsupported contact lifecycle status.")
        updates.append("lifecycle_status = %s")
        params.append(status)
    if "owner_id" in changes:
        updates.append("owner_id = %s")
        params.append(_validate_owner(changes["owner_id"]))
    if not updates:
        raise CRMValidationError("No supported contact fields were provided.")
    updates.append("updated_at = NOW()")
    params.append(contact_id)
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            UPDATE public.crm_contacts SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, organization_id, company_name, first_name, last_name, email,
                      phone, lifecycle_status, source, owner_id, created_at, updated_at
            """,
            params,
        )
        row = cursor.fetchone()
    if row is None:
        raise CRMNotFound("Contact not found.")
    fields = ("id", "organization_id", "company_name", "first_name", "last_name", "email",
              "phone", "lifecycle_status", "source", "owner_id", "created_at", "updated_at")
    return dict(zip(fields, row))


def list_opportunities(*, search="", stage="", organization_id=None, limit=25, offset=0):
    clauses, params = [], []
    if search:
        clauses.append("(o.name ILIKE %s OR c.email ILIKE %s OR c.company_name ILIKE %s)")
        params.extend([f"%{search}%"] * 3)
    if stage:
        clauses.append("o.stage = %s")
        params.append(stage)
    if organization_id:
        clauses.append("o.organization_id = %s")
        params.append(_uuid(organization_id, "organization_id"))
    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    fields = ("id", "organization_id", "contact_id", "contact_name", "company_name", "name",
              "stage", "amount", "currency", "expected_close_date", "owner_id", "created_at", "updated_at")
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT o.id, o.organization_id, o.contact_id,
                   concat_ws(' ', c.first_name, c.last_name) AS contact_name,
                   c.company_name, o.name, o.stage, o.amount, o.currency,
                   o.expected_close_date, o.owner_id, o.created_at, o.updated_at
            FROM public.crm_opportunities o
            LEFT JOIN public.crm_contacts c ON c.id = o.contact_id
            {where_sql}
            ORDER BY o.created_at DESC LIMIT %s OFFSET %s
            """,
            [*params, limit, offset],
        )
        rows = cursor.fetchall()
        cursor.execute(
            f"SELECT COUNT(*) FROM public.crm_opportunities o LEFT JOIN public.crm_contacts c ON c.id = o.contact_id{where_sql}",
            params,
        )
        total = cursor.fetchone()[0]
    return {"items": [dict(zip(fields, row)) for row in rows], "total": total, "limit": limit, "offset": offset}


def _validate_amount(value):
    if value in (None, ""):
        return None
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise CRMValidationError("amount must be a valid decimal number.")
    if not amount.is_finite() or amount < 0 or amount > Decimal("999999999999.99"):
        raise CRMValidationError("amount must be between 0 and 999999999999.99.")
    return amount


def _validate_close_date(value):
    if value in (None, ""):
        return None
    try:
        return date.fromisoformat(value) if isinstance(value, str) else value
    except ValueError:
        raise CRMValidationError("expected_close_date must use YYYY-MM-DD format.")


def create_opportunity(*, organization_id, name, contact_id=None, stage="qualification",
                       amount=None, currency="EUR", expected_close_date=None, owner_id=None):
    organization_id = _uuid(organization_id, "organization_id")
    _validate_org(organization_id)
    name = _clean_text(name, "name", 200, required=True)
    if not isinstance(stage, str) or stage not in OPPORTUNITY_STAGES:
        raise CRMValidationError("Unsupported opportunity stage.")
    if not isinstance(currency, str) or currency.upper() not in CURRENCIES:
        raise CRMValidationError("Unsupported currency.")
    contact_id = _validate_contact_for_org(contact_id, organization_id)
    amount = _validate_amount(amount)
    expected_close_date = _validate_close_date(expected_close_date)
    owner_id = _validate_owner(owner_id)
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO public.crm_opportunities
              (organization_id, contact_id, name, stage, amount, currency, expected_close_date, owner_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id, organization_id, contact_id, name, stage, amount, currency,
                      expected_close_date, owner_id, created_at, updated_at
            """,
            [organization_id, contact_id, name, stage, amount, currency.upper(),
             expected_close_date, owner_id],
        )
        row = cursor.fetchone()
    fields = ("id", "organization_id", "contact_id", "name", "stage", "amount", "currency",
              "expected_close_date", "owner_id", "created_at", "updated_at")
    return dict(zip(fields, row))


def update_opportunity(opportunity_id, **changes):
    opportunity_id = _uuid(opportunity_id, "opportunity_id")
    updates, params = [], []
    if "name" in changes:
        updates.append("name = %s")
        params.append(_clean_text(changes["name"], "name", 200, required=True))
    if "stage" in changes:
        stage = changes["stage"]
        if not isinstance(stage, str) or stage not in OPPORTUNITY_STAGES:
            raise CRMValidationError("Unsupported opportunity stage.")
        updates.append("stage = %s")
        params.append(stage)
    if "amount" in changes:
        updates.append("amount = %s")
        params.append(_validate_amount(changes["amount"]))
    if "currency" in changes:
        currency = changes["currency"]
        if not isinstance(currency, str) or currency.upper() not in CURRENCIES:
            raise CRMValidationError("Unsupported currency.")
        updates.append("currency = %s")
        params.append(currency.upper())
    if "expected_close_date" in changes:
        updates.append("expected_close_date = %s")
        params.append(_validate_close_date(changes["expected_close_date"]))
    if "owner_id" in changes:
        updates.append("owner_id = %s")
        params.append(_validate_owner(changes["owner_id"]))
    if not updates:
        raise CRMValidationError("No supported opportunity fields were provided.")
    updates.append("updated_at = NOW()")
    params.append(opportunity_id)
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            UPDATE public.crm_opportunities SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, organization_id, contact_id, name, stage, amount, currency,
                      expected_close_date, owner_id, created_at, updated_at
            """,
            params,
        )
        row = cursor.fetchone()
    if row is None:
        raise CRMNotFound("Opportunity not found.")
    fields = ("id", "organization_id", "contact_id", "name", "stage", "amount", "currency",
              "expected_close_date", "owner_id", "created_at", "updated_at")
    return dict(zip(fields, row))
