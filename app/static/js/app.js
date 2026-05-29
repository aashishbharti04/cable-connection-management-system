/* Cable Connection Management System — progressive enhancement.
   The app is fully usable without JS; this layer adds theme switching,
   the mobile menu, button loading states, confirm dialogs and toast dismissal. */
(function () {
  "use strict";

  const root = document.documentElement;

  /* ---- Theme toggle ----------------------------------------------------- */
  function applyTheme(theme) {
    root.classList.toggle("dark", theme === "dark");
    document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(theme === "dark"));
    });
  }

  window.toggleTheme = function () {
    const next = root.classList.contains("dark") ? "light" : "dark";
    try { localStorage.setItem("theme", next); } catch (e) {}
    applyTheme(next);
  };

  /* ---- Mobile navigation ------------------------------------------------ */
  window.toggleMobileNav = function () {
    const menu = document.getElementById("mobile-nav");
    if (!menu) return;
    const open = menu.toggleAttribute("data-open");
    const trigger = document.querySelector("[data-mobile-trigger]");
    if (trigger) trigger.setAttribute("aria-expanded", String(open));
  };

  /* ---- Button loading states (native form submits) --------------------- */
  document.addEventListener("submit", function (event) {
    const form = event.target;
    if (form.hasAttribute("data-no-loading")) return;
    const btn = form.querySelector('button[type="submit"], button:not([type])');
    if (btn) btn.classList.add("is-loading");
  });

  /* ---- Confirm dialogs (data-confirm="message") ------------------------- */
  document.addEventListener("submit", function (event) {
    const form = event.target;
    const message = form.getAttribute("data-confirm");
    if (message && !window.confirm(message)) {
      event.preventDefault();
      const btn = form.querySelector("button");
      if (btn) btn.classList.remove("is-loading");
    }
  });

  /* ---- Toast auto-dismiss ----------------------------------------------- */
  function wireToasts(scope) {
    (scope || document).querySelectorAll(".toast").forEach((toast) => {
      if (toast.dataset.wired) return;
      toast.dataset.wired = "1";
      const close = () => {
        toast.style.opacity = "0";
        toast.style.transform = "translateX(16px)";
        setTimeout(() => toast.remove(), 200);
      };
      const closeBtn = toast.querySelector(".toast-close");
      if (closeBtn) closeBtn.addEventListener("click", close);
      setTimeout(close, 4500);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    wireToasts(document);
  });
})();
