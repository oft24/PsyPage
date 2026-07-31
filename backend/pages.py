from datetime import date

from flask import Blueprint, current_app, render_template


pages = Blueprint("pages", __name__)


@pages.app_context_processor
def inject_site_settings():
    return {
        "site": {
            "phone": current_app.config["CONTACT_PHONE"],
            "email": current_app.config["CONTACT_EMAIL"],
            "whatsapp": current_app.config["WHATSAPP_NUMBER"],
            "price": current_app.config["SESSION_PRICE"],
            "maps_url": current_app.config["GOOGLE_MAPS_URL"],
            "doctoralia_url": current_app.config["DOCTORALIA_URL"],
            "year": date.today().year,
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

