import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, g, redirect, request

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
        SITE_URL=os.getenv("SITE_URL", "https://psicologamaryluna.com"),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.register_blueprint(pages)

    @app.before_request
    def create_csp_nonce():
        g.csp_nonce = secrets.token_urlsafe(16)
        if request.host.split(":", 1)[0].lower() == "www.psicologamaryluna.com":
            target = f"{app.config['SITE_URL'].rstrip('/')}{request.full_path}"
            return redirect(target.rstrip("?"), code=308)

    @app.after_request
    def secure_response(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=()",
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; base-uri 'self'; form-action 'self'; "
            "frame-ancestors 'none'; object-src 'none'; img-src 'self' data:; "
            f"style-src 'self'; script-src 'self' 'nonce-{g.csp_nonce}' https://static.cloudflareinsights.com; "
            "connect-src 'self' https://cloudflareinsights.com",
        )
        if not app.testing:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response

    return app
