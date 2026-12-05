document.addEventListener("DOMContentLoaded", () => {
  const file = document.querySelector("input[type=file]");
  if (file) {
    file.addEventListener("change", () => {
      const hint = document.querySelector("[data-file-name]");
      if (hint && file.files[0]) hint.textContent = file.files[0].name;
    });
  }

  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => links.classList.toggle("open"));
  }

  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.querySelector(btn.getAttribute("data-toggle-password"));
      if (!input) return;
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Hide" : "Show";
    });
  });

  document.querySelectorAll(".demo-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const email = document.querySelector("#email");
      const password = document.querySelector("#password");
      if (email) email.value = chip.dataset.email || "";
      if (password) {
        password.value = chip.dataset.password || "";
        password.type = "password";
      }
      document.querySelectorAll(".demo-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      const eye = document.querySelector("[data-toggle-password]");
      if (eye) eye.textContent = "Show";
    });
  });

  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.querySelector(btn.getAttribute("data-copy"));
      if (!target) return;
      await navigator.clipboard.writeText(target.innerText);
      btn.textContent = "Copied";
      setTimeout(() => (btn.textContent = "Copy"), 1200);
    });
  });
});
