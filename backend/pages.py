from datetime import date

from flask import Blueprint, Response, current_app, render_template, request


pages = Blueprint("pages", __name__)


@pages.app_context_processor
def inject_site_settings():
    site_url = current_app.config["SITE_URL"].rstrip("/")
    return {
        "site": {
            "phone": current_app.config["CONTACT_PHONE"],
            "email": current_app.config["CONTACT_EMAIL"],
            "whatsapp": current_app.config["WHATSAPP_NUMBER"],
            "prices": [("Terapia individual", "$1,000"), ("Terapia de pareja", "$1,200"), ("Terapia familiar", "$1,200")],
            "maps_url": current_app.config["GOOGLE_MAPS_URL"],
            "doctoralia_url": current_app.config["DOCTORALIA_URL"],
            "year": date.today().year,
            "url": site_url,
            "canonical": f"{site_url}{request.path if request.path != '/' else ''}",
        }
    }


@pages.get("/")
def home():
    return render_template("pages/home.html", active="home")


@pages.get("/sobre-mi")
def about():
    return render_template("pages/about.html", active="about")


@pages.get("/servicios")
def services():
    return render_template("pages/services.html", active="services")


@pages.get("/enfoque")
def approach():
    return render_template("pages/approach.html", active="approach")


@pages.get("/preguntas-frecuentes")
def faq():
    return render_template("pages/faq.html", active="faq")


@pages.get("/contacto")
def contact():
    return render_template("pages/contact.html", active="contact")


@pages.get("/agendar")
def booking():
    return render_template("pages/booking.html", active="booking")


@pages.get("/aviso-de-privacidad")
def privacy():
    return render_template("pages/legal.html", kind="privacy", active="")


@pages.get("/terminos-de-servicio")
def terms():
    return render_template("pages/legal.html", kind="terms", active="")


@pages.get("/robots.txt")
def robots():
    site_url = current_app.config["SITE_URL"].rstrip("/")
    return Response(
        f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n",
        mimetype="text/plain",
    )


@pages.get("/sitemap.xml")
def sitemap():
    site_url = current_app.config["SITE_URL"].rstrip("/")
    paths = (
        "", "/sobre-mi", "/servicios", "/enfoque",
        "/preguntas-frecuentes", "/contacto", "/agendar",
        "/aviso-de-privacidad", "/terminos-de-servicio",
    )
    urls = "".join(f"<url><loc>{site_url}{path}</loc></url>" for path in paths)
    return Response(
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        mimetype="application/xml",
    )

