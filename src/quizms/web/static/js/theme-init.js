// Applies the saved (or OS-preferred) theme before first paint to
// avoid a flash of the wrong theme. Loaded synchronously in <head>.
(function () {
  // A ?theme=light|dark URL parameter wins (handy for shared links),
  // then the saved preference, then the OS preference.
  var fromUrl = null;
  try { fromUrl = new URLSearchParams(window.location.search).get("theme"); } catch (e) { /* old browser */ }
  var stored = null;
  try { stored = localStorage.getItem("quizms-theme"); } catch (e) { /* private mode */ }
  var theme = fromUrl === "light" || fromUrl === "dark"
    ? fromUrl
    : stored === "light" || stored === "dark"
      ? stored
      : (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.setAttribute("data-theme", theme);
  document.documentElement.classList.add("preload");
})();
