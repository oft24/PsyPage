from datetime import date, timedelta

import pytest

from backend import create_app


@pytest.fixture()
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite3"),
            "APPOINTMENT_STORAGE": "sqlite",
            "RESEND_API_KEY": "",
            "NOTIFICATION_EMAIL": "",
        }
    )


@pytest.fixture()
def client(app):
    return app.test_client()


def next_weekday():
    candidate = date.today() + timedelta(days=1)
    while candidate.weekday() == 6:
        candidate += timedelta(days=1)
    return candidate.isoformat()


def test_public_pages_load(client):
    paths = (
        "/",
        "/sobre-mi",
        "/servicios",
        "/enfoque",
        "/preguntas-frecuentes",
        "/contacto",
        "/agendar",
        "/aviso-de-privacidad",
        "/terminos-de-servicio",
    )
    for path in paths:
        assert client.get(path).status_code == 200


def test_profile_photo_without_office_hero_and_doctoralia_link(client):
    home = client.get("/").get_data(as_text=True)
    booking = client.get("/agendar").get_data(as_text=True)
    assert "/static/img/mary-luna.png" in home
    assert "/static/img/consultorio-mary-luna.png" not in home
    assert "hero-art" in home
    assert "https://www.doctoralia.com.mx/perfil/mary-luna" in booking
    assert 'rel="noopener noreferrer"' in booking


def test_verified_testimonials_are_rendered(client):
    home = client.get("/").get_data(as_text=True)
    assert "Me sentí muy cómodo en la primera cita" in home
    assert "Una persona muy profesional, amable y capacitada" in home
    assert "Me gustó mucho la atención brindada" in home
    assert "Consultar las 81 opiniones en Doctoralia" in home


def test_professional_profile_and_service_summaries_are_rendered(client):
    home = client.get("/").get_data(as_text=True)
    about = client.get("/sobre-mi").get_data(as_text=True)
    services = client.get("/servicios").get_data(as_text=True)

    assert "Cédula profesional 11986633" in home
    assert "Maestría en Terapia Cognitivo Conductual" not in home
    assert "Cédula profesional: 11986633" in about
    assert "Maestría en Terapia Breve Sistémica" in about
    assert "81 opiniones publicadas en Doctoralia" in about
    assert 'href="/servicios#depresion"' in home
    assert 'id="depresion"' in services
    assert "Codependencia y dificultades relacionales" in services
    assert "Psicoterapia afirmativa LGBT+" in services
    assert "no sustituye una evaluación profesional" in services


def test_sticky_header_original_mark_and_clickable_service_cards(client):
    home = client.get("/").get_data(as_text=True)

    assert 'class="site-chrome"' in home
    assert '<span class="brand-mark" aria-hidden="true">Ψ</span>' in home
    assert 'class="info-card" href="/servicios#terapia-pareja"' in home
    assert '<span class="line-icon" aria-hidden="true"></span>' in home
    assert "⌁" not in home
    assert "Conocer más" not in home


def test_booking_opens_whatsapp_with_prefilled_request(client):
    booking = client.get("/agendar").get_data(as_text=True)

    assert 'data-whatsapp-number="528119625639"' in booking
    assert "Continuar en WhatsApp" in booking
    assert "Podré revisar el mensaje antes de enviarlo" in booking

    with open("frontend/static/js/booking.js", encoding="utf-8") as script_file:
        booking_script = script_file.read()

    assert "https://wa.me/" in booking_script
    assert 'fetch("/api/appointments"' not in booking_script
    assert "Modalidad:" in booking_script
    assert "Horario:" in booking_script


def test_availability_and_booking_conflict(client):
    appointment_date = next_weekday()
    availability = client.get(f"/api/availability?date={appointment_date}&mode=presencial")
    assert availability.status_code == 200
    assert len(availability.get_json()["slots"]) == 5

    payload = {
        "name": "Persona de Prueba",
        "phone": "8112345678",
        "email": "persona@example.com",
        "mode": "presencial",
        "date": appointment_date,
        "time": "11:00",
        "notes": "Primera consulta",
        "consent": True,
    }
    created = client.post("/api/appointments", json=payload)
    assert created.status_code == 201
    assert created.get_json()["appointment_id"] > 0
    assert created.get_json()["notification_sent"] is False

    conflict = client.post("/api/appointments", json=payload)
    assert conflict.status_code == 409


def test_booking_rejects_invalid_fields(client):
    response = client.post("/api/appointments", json={"name": "x"})
    assert response.status_code == 400
    assert "phone" in response.get_json()["fields"]


def test_contact_message_is_saved(client):
    response = client.post(
        "/api/contact",
        json={
            "name": "Persona de Prueba",
            "email": "persona@example.com",
            "phone": "",
            "message": "Quisiera recibir información sobre una consulta.",
        },
    )
    assert response.status_code == 201
