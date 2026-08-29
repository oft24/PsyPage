const form = document.querySelector("#booking-form");
const dateInput = document.querySelector("#booking-date");
const slots = document.querySelector("#slot-grid");
const statusBox = document.querySelector("#booking-status");
const today = new Date();
const maxDate = new Date(today);
maxDate.setDate(today.getDate() + 90);
const toISO = (date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
};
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

function formatDate(value) {
  const date = new Date(`${value}T12:00:00`);
  return new Intl.DateTimeFormat("es-MX", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(date);
}

function buildWhatsAppMessage(data) {
  const mode = data.get("mode") === "en_linea" ? "En línea" : "Presencial";
  const lines = [
    "Hola, Lic. Mary Luna. Quiero solicitar una cita.",
    "",
    `Nombre: ${data.get("name").trim()}`,
    `Teléfono: ${data.get("phone").trim()}`,
    `Modalidad: ${mode}`,
    `Fecha: ${formatDate(data.get("date"))}`,
    `Horario: ${formatTime(data.get("time"))}`,
  ];
  const email = data.get("email").trim();
  const notes = data.get("notes").trim();
  if (email) lines.push(`Correo: ${email}`);
  if (notes) lines.push(`Nota: ${notes}`);
  lines.push("", "Entiendo que el horario está sujeto a confirmación.");
  return lines.join("\n");
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  statusBox.textContent = "";
  statusBox.className = "form-status";
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }
  if (!form.querySelector('input[name="time"]:checked')) {
    statusBox.textContent = "Selecciona uno de los horarios para continuar.";
    statusBox.className = "form-status error";
    return;
  }

  const data = new FormData(form);
  if (data.get("website")) return;
  const whatsappNumber = (form.dataset.whatsappNumber || "").replace(/\D/g, "");
  if (!whatsappNumber) {
    statusBox.textContent = "No pudimos abrir WhatsApp. Llama al 81 1962 5639 para solicitar tu cita.";
    statusBox.className = "form-status error";
    return;
  }

  const whatsappUrl = `https://wa.me/${whatsappNumber}?text=${encodeURIComponent(buildWhatsAppMessage(data))}`;
  const whatsappLink = document.createElement("a");
  whatsappLink.href = whatsappUrl;
  whatsappLink.target = "_blank";
  whatsappLink.rel = "noopener noreferrer";
  whatsappLink.textContent = "Abrir WhatsApp";
  statusBox.replaceChildren(
    "WhatsApp tiene tu solicitud preparada. Revisa el mensaje y presiona Enviar. ",
    whatsappLink,
  );
  statusBox.className = "form-status success";
  whatsappLink.click();
});

const requestedMode = new URLSearchParams(location.search).get("mode");
if (requestedMode === "en_linea") form.querySelector('[value="en_linea"]').checked = true;

