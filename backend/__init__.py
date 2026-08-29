import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from . import database
from .api import api
from .pages import pages


def create_app(test_config=None):
    project_root = Path(__file__).resolve().parent.parent
    frontend_root = project_root / "frontend"
    instance_root = (
        Path(os.getenv("TMPDIR", "/tmp")) / "mary-luna"
        if os.getenv("VERCEL")
        else project_root / "instance"
    )
    load_dotenv(project_root / ".env")

    app = Flask(
        __name__,
        template_folder=str(frontend_root / "templates"),
        static_folder=str(frontend_root / "static"),
        static_url_path="/static",
        instance_path=str(instance_root),
    )
    app.config.from_mapping(
        DATABASE=str(instance_root / "mary_luna.sqlite3"),
        MAX_CONTENT_LENGTH=32 * 1024,
        WHATSAPP_NUMBER=os.getenv("WHATSAPP_NUMBER", "528119625639"),
        CONTACT_PHONE=os.getenv("CONTACT_PHONE", "81 1962 5639"),
        CONTACT_EMAIL=os.getenv("CONTACT_EMAIL", "maryreyesv@gmail.com"),
        SESSION_PRICE=os.getenv(
            "SESSION_PRICE",
            "Desde $800 MXN · Confirma según servicio",
        ),
        GOOGLE_MAPS_URL=os.getenv(
            "GOOGLE_MAPS_URL",
            "https://maps.google.com/?q=Santa+Claudia+1339,+La+Purisima,+Guadalupe,+Nuevo+Leon+67123",
        ),
        DOCTORALIA_URL=os.getenv(
            "DOCTORALIA_URL",
            "https://www.doctoralia.com.mx/perfil/mary-luna",
        ),
        APPOINTMENT_STORAGE=os.getenv("APPOINTMENT_STORAGE", "auto"),
        SUPABASE_URL=os.getenv("SUPABASE_URL")
        or os.getenv("NEXT_PUBLIC_SUPABASE_URL", ""),
        SUPABASE_PUBLISHABLE_KEY=os.getenv("SUPABASE_PUBLISHABLE_KEY")
        or os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", ""),
        RESEND_API_KEY=os.getenv("RESEND_API_KEY", ""),
        RESEND_FROM=os.getenv(
            "RESEND_FROM",
            "Mary Luna Citas <citas@marylunapsicologa.com>",
        ),
        NOTIFICATION_EMAIL=os.getenv("NOTIFICATION_EMAIL", ""),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    database.init_app(app)
    app.register_blueprint(pages)
    app.register_blueprint(api)

    with app.app_context():
        database.init_db()

    return app
