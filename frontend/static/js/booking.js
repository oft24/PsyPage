const form = document.querySelector("#booking-form");
const dateInput = document.querySelector("#booking-date");
const slots = document.querySelector("#slot-grid");
const statusBox = document.querySelector("#booking-status");
const today = new Date();
const maxDate = new Date(today);
maxDate.setDate(today.getDate() + 90);
const toISO = (date) => date.toISOString().slice(0, 10);
dateInput.min = toISO(today);
dateInput.max = toISO(maxDate);

const selectedMode = () => form.querySelector('input[name="mode"]:checked').value;

async function loadAvailability() {
  if (!dateInput.value) return;
  slots.innerHTML = '<p class="muted">Consultando horarios…</p>';
  try {
    const response = await fetch(`/api/availability?date=${encodeURIComponent(dateInput.value)}&mode=${selectedMode()}`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.message);
    const available = result.slots.filter((slot) => slot.available);
    slots.innerHTML = available.length
      ? available.map((slot) => `<label><input type="radio" name="time" value="${slot.time}" required><span>${formatTime(slot.time)}</span></label>`).join("")
      : '<p class="muted">No hay horarios libres ese día. Elige otra fecha.</p>';
  } catch (error) {
    slots.innerHTML = `<p class="error">${error.message || "No se pudo consultar la disponibilidad."}</p>`;
  }
}

function formatTime(value) {
  const [hour, minute] = value.split(":").map(Number);
  const suffix = hour >= 12 ? "PM" : "AM";
  return `${((hour + 11) % 12) + 1}:${String(minute).padStart(2, "0")} ${suffix}`;
}

dateInput.addEventListener("change", loadAvailability);
form.querySelectorAll('input[name="mode"]').forEach((input) => input.addEventListener("change", loadAvailability));

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(form);
  const payload = Object.fromEntries(data);
  payload.consent = data.get("consent") === "on";
  const button = form.querySelector('button[type="submit"]');
  button.disabled = true;
  statusBox.textContent = "Registrando tu solicitud…";
  try {
    const response = await fetch("/api/appointments", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)});
    const result = await response.json();
    statusBox.textContent = result.message;
    statusBox.className = `form-status ${response.ok ? "success" : "error"}`;
    if (response.ok) {
      form.reset();
      slots.innerHTML = '<p class="muted">Solicitud registrada. Te contactaremos para confirmarla.</p>';
      dateInput.min = toISO(today);
    } else if (response.status === 409) {
      loadAvailability();
    }
  } catch {
    statusBox.textContent = "No pudimos registrar la solicitud. Intenta nuevamente.";
    statusBox.className = "form-status error";
  } finally {
    button.disabled = false;
  }
});

const requestedMode = new URLSearchParams(location.search).get("mode");
if (requestedMode === "en_linea") form.querySelector('[value="en_linea"]').checked = true;

