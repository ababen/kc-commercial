// Daniel Real Estate — form handling and mobile nav. No dependencies.
// Forms post to /api/lead (Vercel Function), which forwards to the GoHighLevel webhook in GHL_WEBHOOK_URL.
// If the endpoint is unreachable or not configured, the form tells the visitor to call.
window.DRE_CONFIG = window.DRE_CONFIG || { FORM_ENDPOINT: "/api/lead/", PHONE: "(772) 732-0206" };

(function () {
  var cfg = window.DRE_CONFIG;

  // Mobile nav sheet
  var toggle = document.querySelector("[data-nav-toggle]");
  var sheet = document.getElementById("nav-sheet");
  if (toggle && sheet) {
    toggle.addEventListener("click", function () {
      var open = sheet.hasAttribute("hidden");
      if (open) sheet.removeAttribute("hidden"); else sheet.setAttribute("hidden", "");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  // Listing filters
  var filters = document.querySelectorAll("[data-filter]");
  function applyFilters() {
    var want = {};
    filters.forEach(function (f) { if (f.value) want[f.dataset.filter] = f.value; });
    var shown = 0;
    document.querySelectorAll("[data-listing]").forEach(function (card) {
      var ok = Object.keys(want).every(function (k) { return card.dataset[k] === want[k]; });
      card.hidden = !ok;
      if (ok) shown++;
    });
    var empty = document.getElementById("listings-empty");
    if (empty) empty.hidden = shown !== 0;
  }
  filters.forEach(function (f) { f.addEventListener("change", applyFilters); });

  // Inquiry forms
  document.querySelectorAll("form[data-inquiry]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var ok = true;
      form.querySelectorAll(".dre-field").forEach(function (f) { f.classList.remove("dre-field--error"); var m = f.querySelector(".dre-field__error"); if (m) m.remove(); });
      function fail(name, msg) {
        ok = false;
        var field = form.querySelector('[name="' + name + '"]').closest(".dre-field");
        field.classList.add("dre-field--error");
        var d = document.createElement("div"); d.className = "dre-field__error"; d.textContent = msg; field.appendChild(d);
      }
      if (!form.name.value.trim()) fail("name", "Enter your name.");
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email.value)) fail("email", "Enter a valid email.");
      if (!ok) return;

      var data = {};
      new FormData(form).forEach(function (v, k) { data[k] = v; });
      data.page = location.pathname;
      data.submitted_at = new Date().toISOString();

      var status = form.querySelector("[data-form-status]");
      if (!cfg.FORM_ENDPOINT) {
        status.textContent = "This form is not connected yet. Please call " + cfg.PHONE + ".";
        status.className = "dre-field__error";
        return;
      }
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      fetch(cfg.FORM_ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.innerHTML = '<p class="dre-form__success">Received. We reply within one business day.</p>';
        })
        .catch(function () {
          btn.disabled = false;
          status.textContent = "Something went wrong. Please call " + cfg.PHONE + ".";
          status.className = "dre-field__error";
        });
    });
  });
})();
