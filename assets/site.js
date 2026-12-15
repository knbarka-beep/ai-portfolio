// Theme button and project filter. Without JavaScript both stay hidden, the device theme applies and every project shows.
(function () {
  var root = document.documentElement;
  var media = matchMedia("(prefers-color-scheme: dark)");
  var btn = document.querySelector(".theme");
  function isDark() {
    return (root.dataset.theme || (media.matches ? "dark" : "light")) === "dark";
  }
  if (btn) {
    var sync = function () { btn.setAttribute("aria-pressed", String(isDark())); };
    btn.hidden = false;
    sync();
    btn.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
      sync();
    });
    media.addEventListener("change", sync);
  }

  var bar = document.querySelector(".filter");
  if (!bar) return;
  var blocks = document.querySelectorAll("[data-f]");
  var status = document.querySelector(".filter-status");
  function show(f) {
    bar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.value === f)); });
    blocks.forEach(function (el) { el.hidden = f !== "all" && el.dataset.f.split(" ").indexOf(f) < 0; });
    var n = [].filter.call(document.querySelectorAll(".tile"), function (t) { return !t.closest("[hidden]"); }).length;
    status.textContent = "Showing " + n + " project" + (n === 1 ? "" : "s");
  }
  bar.hidden = false;
  bar.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (b) show(b.value);
  });
  // A menu link to a section the filter hides shows everything again.
  addEventListener("hashchange", function () {
    var t = document.getElementById(location.hash.slice(1));
    if (t && t.closest("[hidden]")) { show("all"); t.scrollIntoView(); }
  });
})();
