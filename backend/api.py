import re
import sqlite3
import uuid
from datetime import date, datetime, timedelta

from flask import Blueprint, current_app, jsonify, request

from .database import get_db
from .notifications import notify_new_appointment
from . import supabase_store


api = Blueprint("api", __name__, url_prefix="/api")
SLOTS = ("09:00", "11:00", "13:00", "16:00", "18:00")
PHONE_RE = re.compile(r"^[0-9+\s()-]{8,20}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def error(message, status=400, fields=None):
    return jsonify({"ok": False, "message": message, "fields": fields or {}}), status


def parse_future_date(raw):
    try:
        selected = datetime.strptime(raw or "", "%Y-%m-%d").date()
    except ValueError:
        return None
    today = date.today()
    if selected < today or selected > today + timedelta(days=90):
        return None
    if selected.weekday() in (6,):
        return None
    return selected


@api.get("/availability")
def availability():
    selected = parse_future_date(request.args.get("date"))
    mode = request.args.get("mode", "presencial")
    if not selected or mode not in ("presencial", "en_linea"):
        return error("Selecciona una fecha y modalidad válidas.")

    if supabase_store.should_use_supabase():
        if not supabase_store.is_configured():
            return error("La agenda en línea aún no está configurada.", 503)
        try:
            booked = supabase_store.get_booked_slots(
                selected.isoformat(),
                mode,
            )
        except supabase_store.SupabaseStoreError:
            return error(
                "No pudimos consultar los horarios. Intenta nuevamente.",
                503,
            )
    else:
        rows = get_db().execute(
            """
            SELECT appointment_time FROM appointments
            WHERE appointment_date = ? AND mode = ? AND status != 'cancelada'
            """,
            (selected.isoformat(), mode),
        ).fetchall()
        booked = {row["appointment_time"] for row in rows}
    return jsonify(
        {
            "ok": True,
            "date": selected.isoformat(),
            "slots": [{"time": slot, "available": slot not in booked} for slot in SLOTS],
        }
    )


@api.post("/appointments")
def create_appointment():
    if not request.is_json:
        return error("Envía la solicitud en formato JSON.", 415)
    data = request.get_json(silent=True) or {}
    if data.get("website"):
        return jsonify({"ok": True, "message": "Solicitud recibida."}), 201

    fields = {}
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    email = str(data.get("email", "")).strip()
    mode = str(data.get("mode", "")).strip()
    selected = parse_future_date(data.get("date"))
    time = str(data.get("time", "")).strip()
    notes = str(data.get("notes", "")).strip()

    if len(name) < 2 or len(name) > 80:
        fields["name"] = "Escribe un nombre válido."
    if not PHONE_RE.fullmatch(phone):
        fields["phone"] = "Escribe un teléfono válido."
    if email and not EMAIL_RE.fullmatch(email):
        fields["email"] = "Escribe un correo válido."
    if mode not in ("presencial", "en_linea"):
        fields["mode"] = "Selecciona una modalidad."
    if not selected:
        fields["date"] = "Selecciona una fecha disponible."
    if time not in SLOTS:
        fields["time"] = "Selecciona un horario disponible."
    if len(notes) > 600:
        fields["notes"] = "El mensaje no puede superar 600 caracteres."
    if data.get("consent") is not True:
        fields["consent"] = "Necesitamos tu autorización para contactarte."
    if fields:
        return error("Revisa los campos indicados.", fields=fields)

    request_id = str(uuid.uuid4())
    appointment = {
        "request_id": request_id,
        "name": name,
        "phone": phone,
        "email": email or None,
        "mode": mode,
        "appointment_date": selected.isoformat(),
        "appointment_time": time,
        "notes": notes or None,
    }
    if supabase_store.should_use_supabase():
        if not supabase_store.is_configured():
            return error("La agenda en línea aún no está configurada.", 503)
        try:
            appointment_id = supabase_store.create_appointment(appointment)
        except supabase_store.SupabaseStoreError as exc:
            if exc.is_conflict:
                return error(
                    "Ese horario acaba de ocuparse. Elige otro disponible.",
                    409,
                )
            return error(
                "No pudimos registrar la cita. Intenta nuevamente.",
                503,
            )
    else:
        try:
            cursor = get_db().execute(
                """
                INSERT INTO appointments
                  (name, phone, email, mode, appointment_date, appointment_time, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    phone,
                    email or None,
                    mode,
                    selected.isoformat(),
                    time,
                    notes or None,
                ),
            )
            get_db().commit()
            appointment_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            return error(
                "Ese horario acaba de ocuparse. Elige otro disponible.",
                409,
            )

    notification_sent = notify_new_appointment(appointment)
    return jsonify(
        {
            "ok": True,
            "appointment_id": appointment_id,
            "notification_sent": notification_sent,
            "message": "Tu solicitud fue registrada. Te contactaremos para confirmarla.",
        }
    ), 201


@api.post("/contact")
def contact_message():
    if not request.is_json:
        return error("Envía la solicitud en formato JSON.", 415)
    data = request.get_json(silent=True) or {}
    if data.get("website"):
        return jsonify({"ok": True, "message": "Mensaje recibido."}), 201

    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    email = str(data.get("email", "")).strip()
    message = str(data.get("message", "")).strip()
    fields = {}
    if len(name) < 2 or len(name) > 80:
        fields["name"] = "Escribe tu nombre."
    if phone and not PHONE_RE.fullmatch(phone):
        fields["phone"] = "Escribe un teléfono válido."
    if email and not EMAIL_RE.fullmatch(email):
        fields["email"] = "Escribe un correo válido."
    if not phone and not email:
        fields["email"] = "Agrega un teléfono o correo para poder responderte."
    if len(message) < 10 or len(message) > 1000:
        fields["message"] = "Escribe un mensaje de entre 10 y 1000 caracteres."
    if fields:
        return error("Revisa los campos indicados.", fields=fields)

    cursor = get_db().execute(
        "INSERT INTO contact_messages (name, phone, email, message) VALUES (?, ?, ?, ?)",
        (name, phone or None, email or None, message),
    )
    get_db().commit()
    return jsonify(
        {"ok": True, "message_id": cursor.lastrowid, "message": "Gracias. Tu mensaje fue recibido."}
    ), 201
