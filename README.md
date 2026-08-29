# Mary Luna — sitio web

Sitio multipágina para un consultorio de psicoterapia. El frontend se encuentra en
`frontend/` y la aplicación y API en `backend/`. Las citas se guardan en Supabase;
SQLite queda disponible para pruebas locales.

## Ejecutar

```powershell
python -m pip install -r requirements.txt
$env:WHATSAPP_NUMBER="5281XXXXXXXX"
python -m flask --app app run --host=0.0.0.0 --port=5000 --no-debugger --no-reload
```

Antes de usar la agenda, ejecuta `supabase/schema.sql` en el SQL Editor del
proyecto Supabase. Después abre `http://127.0.0.1:5000` en este equipo o la
dirección IPv4 local que Flask muestra en la terminal para acceder desde otro
dispositivo de la misma red.

## Configuración opcional

- `WHATSAPP_NUMBER`: número con código de país, sin espacios ni `+`.
- `CONTACT_PHONE`
- `CONTACT_EMAIL`
- `SESSION_PRICE`
- `GOOGLE_MAPS_URL`
- `DOCTORALIA_URL`
- `SUPABASE_URL` y `SUPABASE_PUBLISHABLE_KEY`
- `APPOINTMENT_STORAGE`: `supabase`, `sqlite` o `auto`
- `RESEND_API_KEY`, `RESEND_FROM` y `NOTIFICATION_EMAIL`

La clave publicable de Supabase puede usarse en clientes públicos; la seguridad
de los datos depende de las políticas RLS incluidas en `supabase/schema.sql`.
Nunca uses una clave secreta de Supabase en el navegador ni la guardes en el
repositorio.

## Validar

```powershell
python -m pytest -q
```
