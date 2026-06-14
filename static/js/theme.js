/**
 * theme.js – VocabVault shared JS
 * =================================
 * Loaded on every page via base.html.
 * Handles: dark/light mode, FAB, flash message auto-dismiss.
 *
 * Page-specific JS should live in static/js/<feature>.js
 * and be loaded with {% block extra_js %} in your template.
 */

(function () {
  "use strict";

  /* ── Theme (dark / light) ─────────────────────────────────────────────── */
  const STORAGE_KEY = "vv-theme";

  function applyTheme(theme) {
    document.body.classList.toggle("dark", theme === "dark");
    document.body.classList.toggle("light", theme !== "dark");
    const icon = document.querySelector(".mode-toggle .toggle-icon");
    if (icon) icon.textContent = theme === "dark" ? "☀️" : "🌙";
  }

  window.toggleMode = function () {
    const next = document.body.classList.contains("dark") ? "light" : "dark";
    localStorage.setItem(STORAGE_KEY, next);
    applyTheme(next);
  };

  // Apply saved theme immediately (before DOMContentLoaded to avoid flash)
  applyTheme(localStorage.getItem(STORAGE_KEY) || "light");

  /* ── Flash message auto-dismiss ───────────────────────────────────────── */
  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".message").forEach((el) => {
      setTimeout(() => {
        el.style.transition = "opacity 0.5s ease";
        el.style.opacity = "0";
        setTimeout(() => el.remove(), 500);
      }, 4000);
    });
  });

  /* ── CSRF helper for fetch() calls ───────────────────────────────────── */
  window.csrfToken = function () {
    return document.cookie
      .split("; ")
      .find((r) => r.startsWith("csrftoken="))
      ?.split("=")[1] ?? "";
  };

})();
