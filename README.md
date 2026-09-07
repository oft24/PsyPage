# Mary Luna — sitio web

Sitio multipágina para un consultorio de psicoterapia. El frontend se encuentra en
`frontend/` y la aplicación Flask en `backend/`. Los formularios no guardan datos:
la agenda prepara una solicitud localmente y abre WhatsApp para que la persona la
revise y la envíe directamente al consultorio.

## Ejecutar

```powershell
python -m pip install -r requirements.txt
$env:WHATSAPP_NUMBER="528119625639"
python -m flask --app app run --host=0.0.0.0 --port=5000 --no-debugger --no-reload
```

Abre `http://127.0.0.1:5000` en este equipo o la
dirección IPv4 local que Flask muestra en la terminal para acceder desde otro
dispositivo de la misma red.

## Configuración opcional

- `WHATSAPP_NUMBER`: número con código de país, sin espacios ni `+`.
- `CONTACT_PHONE`
- `CONTACT_EMAIL`
- `SESSION_PRICE`
- `GOOGLE_MAPS_URL`
- `DOCTORALIA_URL`
- `SITE_URL`: URL canónica pública.

El sitio público no expone endpoints para guardar citas o mensajes. Los archivos
de integración anteriores permanecen únicamente como referencia y no se registran
en la aplicación.

## Validar

```powershell
python -m pytest -q
```
