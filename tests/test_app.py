import pytest

from backend import create_app


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    test_root = tmp_path_factory.mktemp("mary-luna")
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(test_root / "test.sqlite3"),
        }
    )


@pytest.fixture(scope="module")
def client(app):
    return app.test_client()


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
        "/robots.txt",
        "/sitemap.xml",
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
    assert "revisar el mensaje antes de enviarlo" in booking

    with open("frontend/static/js/booking.js", encoding="utf-8") as script_file:
        booking_script = script_file.read()

    assert "https://wa.me/" in booking_script
    assert 'fetch(' not in booking_script
    assert "Modalidad:" in booking_script
    assert "Horario preferido:" in booking_script
    assert "Fecha deseada" in booking
    assert "La fecha no queda reservada todavía" in booking


def test_public_apis_do_not_collect_personal_data(client):
    assert client.get("/api/availability?date=2026-10-10&mode=presencial").status_code == 404
    assert client.post("/api/appointments", json={"name": "Persona"}).status_code == 404
    assert client.post("/api/contact", json={"name": "Persona"}).status_code == 404


def test_seo_and_security_metadata(client):
    response = client.get("/")
    home = response.get_data(as_text=True)
    assert 'rel="canonical" href="https://psicologamaryluna.com"' in home
    assert 'application/ld+json' in home
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert "https://psicologamaryluna.com/agendar" in client.get("/sitemap.xml").get_data(as_text=True)


def test_contact_uses_direct_channels_without_storage_form(client):
    contact = client.get("/contacto").get_data(as_text=True)
    assert 'id="contact-form"' not in contact
    assert "Este sitio no guarda mensajes ni datos de contacto" in contact
    assert 'href="/agendar"' in contact


def test_www_redirects_to_canonical_domain(client):
    response = client.get(
        "/agendar?mode=en_linea",
        base_url="https://www.psicologamaryluna.com",
    )

    assert response.status_code == 308
    assert response.headers["Location"] == (
        "https://psicologamaryluna.com/agendar?mode=en_linea"
    )
