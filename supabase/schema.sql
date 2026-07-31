-- Ejecutar una vez en Supabase > SQL Editor.
-- Crea la tabla de citas, protege los datos personales y expone únicamente
-- los horarios ocupados necesarios para el calendario público.

create extension if not exists pgcrypto;

create table if not exists public.appointments (
  id uuid primary key default gen_random_uuid(),
  request_id uuid not null unique,
  name text not null check (char_length(name) between 2 and 80),
  phone text not null check (char_length(phone) between 8 and 20),
  email text,
  mode text not null check (mode in ('presencial', 'en_linea')),
  appointment_date date not null,
  appointment_time time not null,
  notes text check (notes is null or char_length(notes) <= 600),
  status text not null default 'solicitada'
    check (status in ('solicitada', 'confirmada', 'cancelada', 'completada')),
  created_at timestamptz not null default now()
);

create unique index if not exists appointments_active_slot_idx
  on public.appointments (appointment_date, appointment_time, mode)
  where status <> 'cancelada';

alter table public.appointments enable row level security;

drop policy if exists "Public can request appointments" on public.appointments;
create policy "Public can request appointments"
  on public.appointments
  for insert
  to anon, authenticated
  with check (
    status = 'solicitada'
    and appointment_date between current_date and current_date + 90
    and extract(isodow from appointment_date) <> 7
  );

-- El público no recibe permisos SELECT sobre appointments.
revoke all on table public.appointments from anon, authenticated;
grant insert (
  request_id,
  name,
  phone,
  email,
  mode,
  appointment_date,
  appointment_time,
  notes
) on table public.appointments to anon, authenticated;

create or replace function public.get_booked_slots(
  p_date date,
  p_mode text
)
returns table (appointment_time time)
language sql
security definer
set search_path = public
stable
as $$
  select a.appointment_time
  from public.appointments as a
  where a.appointment_date = p_date
    and a.mode = p_mode
    and a.status <> 'cancelada';
$$;

revoke all on function public.get_booked_slots(date, text) from public;
grant execute on function public.get_booked_slots(date, text)
  to anon, authenticated;

