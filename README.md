# Mary Luna — sitio web

Sitio multipágina para un consultorio de psicoterapia. El frontend se encuentra en
`frontend/` y la aplicación, API y persistencia en `backend/`.

## Ejecutar

```powershell
python -m pip install -r requirements.txt
$env:WHATSAPP_NUMBER="5281XXXXXXXX"
python app.py
```

Abre `http://127.0.0.1:5000`.

## Configuración opcional

- `WHATSAPP_NUMBER`: número con código de país, sin espacios ni `+`.
- `CONTACT_PHONE`
- `CONTACT_EMAIL`
- `SESSION_PRICE`
- `GOOGLE_MAPS_URL`
- `DOCTORALIA_URL`

Las solicitudes se almacenan en `instance/mary_luna.sqlite3`.

## Validar

```powershell
python -m pytest -q
```
