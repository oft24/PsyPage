const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector(".main-nav");

menuButton?.addEventListener("click", () => {
  const open = navigation.classList.toggle("open");
  menuButton.setAttribute("aria-expanded", String(open));
});

navigation?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => {
  navigation.classList.remove("open");
  menuButton.setAttribute("aria-expanded", "false");
}));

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

