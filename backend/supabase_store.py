import json
from urllib import error, parse, request

from flask import current_app


class SupabaseStoreError(RuntimeError):
    def __init__(self, message, status=None, code=None):
        super().__init__(message)
        self.status = status
        self.code = code

    @property
    def is_conflict(self):
        return self.status == 409 or self.code == "23505"


def is_configured():
    return bool(
        current_app.config.get("SUPABASE_URL")
        and current_app.config.get("SUPABASE_PUBLISHABLE_KEY")
    )


def should_use_supabase():
    backend = current_app.config.get("APPOINTMENT_STORAGE", "auto").lower()
    if backend == "sqlite":
        return False
    if backend == "supabase":
        return True
    return is_configured()


def _call(path, method="GET", payload=None, query=None, return_minimal=False):
    base_url = current_app.config["SUPABASE_URL"].rstrip("/")
    key = current_app.config["SUPABASE_PUBLISHABLE_KEY"]
    url = f"{base_url}/rest/v1/{path.lstrip('/')}"
    if query:
        url = f"{url}?{parse.urlencode(query)}"

    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if return_minimal:
        headers["Prefer"] = "return=minimal"

    http_request = request.Request(
        url,
        data=body,
        headers=headers,
        method=method,
    )
    try:
        with request.urlopen(http_request, timeout=8) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            details = json.loads(raw)
        except json.JSONDecodeError:
            details = {}
        raise SupabaseStoreError(
            details.get("message", "Supabase rechazó la operación."),
            status=exc.code,
            code=details.get("code"),
        ) from exc
    except (error.URLError, TimeoutError) as exc:
        raise SupabaseStoreError(
            "No fue posible conectar con Supabase.",
            status=503,
        ) from exc


def get_booked_slots(appointment_date, mode):
    rows = _call(
        "rpc/get_booked_slots",
        method="POST",
        payload={"p_date": appointment_date, "p_mode": mode},
    )
    return {
        str(row["appointment_time"])[:5]
        for row in (rows or [])
        if row.get("appointment_time")
    }


def create_appointment(record):
    _call(
        "appointments",
        method="POST",
        payload=record,
        return_minimal=True,
    )
    return record["request_id"]

