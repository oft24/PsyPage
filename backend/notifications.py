import html
import json
import logging
from urllib import error, request

from flask import current_app


logger = logging.getLogger(__name__)


def notify_new_appointment(appointment):
    api_key = current_app.config.get("RESEND_API_KEY")
    recipient = current_app.config.get("NOTIFICATION_EMAIL")
    if not api_key or not recipient:
        return False

    mode = (
        "Presencial"
        if appointment["mode"] == "presencial"
        else "En línea"
    )
    safe = {key: html.escape(str(value or "—")) for key, value in appointment.items()}
    payload = {
        "from": current_app.config["RESEND_FROM"],
        "to": [recipient],
        "subject": f"Nueva solicitud de cita · {safe['appointment_date']} {safe['appointment_time']}",
        "html": (
            "<h2>Nueva solicitud de cita</h2>"
            f"<p><strong>Paciente:</strong> {safe['name']}</p>"
            f"<p><strong>Teléfono:</strong> {safe['phone']}</p>"
            f"<p><strong>Correo:</strong> {safe['email']}</p>"
            f"<p><strong>Modalidad:</strong> {html.escape(mode)}</p>"
            f"<p><strong>Fecha:</strong> {safe['appointment_date']}</p>"
            f"<p><strong>Hora:</strong> {safe['appointment_time']}</p>"
            "<p>Ingresa al panel de Supabase para revisar la solicitud.</p>"
        ),
    }
    http_request = request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Idempotency-Key": f"appointment/{appointment['request_id']}",
        },
        method="POST",
    )
    try:
        with request.urlopen(http_request, timeout=8) as response:
            return 200 <= response.status < 300
    except (error.URLError, TimeoutError):
        logger.exception("No se pudo enviar la notificación de la cita.")
        return False

