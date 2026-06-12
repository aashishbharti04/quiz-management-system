// QuizMS dashboard interactions: theme toggle, mobile nav, flash
// dismissal, delete confirmations, button loading states, and the
// animated accuracy bars. No frameworks, no external requests.
(function () {
  "use strict";

  var root = document.documentElement;

  // Remove the skeleton shimmer once everything has loaded.
  window.addEventListener("load", function () {
    setTimeout(function () { root.classList.remove("preload"); }, 250);
  });

  // Theme toggle ----------------------------------------------------
  var themeToggle = document.getElementById("theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("quizms-theme", next); } catch (e) { /* ignore */ }
    });
  }

  // Mobile navigation ------------------------------------------------
  var navToggle = document.getElementById("nav-toggle");
  var navLinks = document.getElementById("nav-links");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", function () {
      var open = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
  }

  // Flash messages: dismiss button + auto-hide success notes ----------
  document.querySelectorAll(".flash").forEach(function (flash) {
    var close = flash.querySelector(".flash-close");
    if (close) {
      close.addEventListener("click", function () { flash.remove(); });
    }
    if (flash.classList.contains("flash-success")) {
      setTimeout(function () {
        flash.style.transition = "opacity 400ms ease";
        flash.style.opacity = "0";
        setTimeout(function () { flash.remove(); }, 400);
      }, 5000);
    }
  });

  // Confirm destructive actions ---------------------------------------
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        event.preventDefault();
      }
    });
  });

  // Loading state on submit buttons -----------------------------------
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector("button[type=submit][data-loading-text]");
      if (button && !button.disabled) {
        button.dataset.originalText = button.textContent;
        button.textContent = button.getAttribute("data-loading-text");
        button.disabled = true;
        // Re-enable if the page doesn't navigate (e.g. confirm cancelled elsewhere).
        setTimeout(function () {
          button.disabled = false;
          button.textContent = button.dataset.originalText;
        }, 8000);
      }
    });
  });

  // Animate accuracy bars to their value -------------------------------
  document.querySelectorAll(".accuracy-fill[data-accuracy]").forEach(function (bar) {
    requestAnimationFrame(function () {
      var value = parseFloat(bar.getAttribute("data-accuracy")) || 0;
      bar.style.width = Math.max(0, Math.min(100, value)) + "%";
    });
  });
})();
