const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector(".main-nav");

function setMenu(open, restoreFocus = false) {
  navigation?.classList.toggle("open", open);
  document.body.classList.toggle("menu-open", open);
  menuButton?.setAttribute("aria-expanded", String(open));
  menuButton?.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
  if (!open && restoreFocus) menuButton?.focus();
}

menuButton?.addEventListener("click", () => setMenu(!navigation.classList.contains("open")));

navigation?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => {
  setMenu(false);
}));

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && navigation?.classList.contains("open")) setMenu(false, true);
});

window.addEventListener("resize", () => {
  if (window.innerWidth > 920) setMenu(false);
});

