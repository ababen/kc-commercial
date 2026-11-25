// Daniel Commercial. Inquiry forms and mobile navigation.

(function () {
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
      if (!form.elements.namedItem("name").value.trim()) fail("name", "Enter your name.");
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.elements.namedItem("email").value)) fail("email", "Enter a valid email.");
      if (!ok) return;

      var data = {};
      new FormData(form).forEach(function (v, k) { data[k] = v; });
      data.page = location.pathname;
      data.sms_consent = form.elements.namedItem("sms_consent").checked;

      var status = form.querySelector("[data-form-status]");
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      fetch(form.action, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.innerHTML = '<p class="dre-form__success">Received. We reply within one business day.</p>';
        })
        .catch(function () {
          btn.disabled = false;
          status.textContent = "Something went wrong. Please call " + form.dataset.phone + ".";
          status.className = "dre-field__error";
        });
    });
  });
})();
