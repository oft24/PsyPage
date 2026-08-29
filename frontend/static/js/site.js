const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector(".main-nav");

function setMenu(open) {
  navigation?.classList.toggle("open", open);
  document.body.classList.toggle("menu-open", open);
  menuButton?.setAttribute("aria-expanded", String(open));
  menuButton?.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
}

menuButton?.addEventListener("click", () => setMenu(!navigation.classList.contains("open")));

navigation?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => {
  setMenu(false);
}));

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") setMenu(false);
});

window.addEventListener("resize", () => {
  if (window.innerWidth > 920) setMenu(false);
});

const contactForm = document.querySelector("#contact-form");
contactForm?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = contactForm.querySelector("button");
  const status = contactForm.querySelector(".form-status");
  const payload = Object.fromEntries(new FormData(contactForm));
  button.disabled = true;
  status.textContent = "Enviando…";
  try {
    const response = await fetch("/api/contact", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)});
    const result = await response.json();
    status.textContent = result.message;
    status.className = `form-status ${response.ok ? "success" : "error"}`;
    if (response.ok) contactForm.reset();
  } catch {
    status.textContent = "No pudimos enviar el mensaje. Intenta nuevamente.";
    status.className = "form-status error";
  } finally {
    button.disabled = false;
  }
});

