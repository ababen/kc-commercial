// Daniel Commercial: mobile menu, lead forms, analytics events. No dependencies.
// Every form posts JSON to /api/lead/ (Vercel Function), which forwards it to the GoHighLevel webhook
// in GHL_WEBHOOK_URL. Until that variable is set the endpoint answers 503 and the form asks the visitor to call.
(function () {
  var PHONE = document.body.getAttribute("data-phone") || "(772) 732-0206";
  var TEL = document.body.getAttribute("data-tel") || "+17727320206";
  var ENDPOINT = "/api/lead/";

  // Vercel Web Analytics custom events (queued until the script loads), plus GA4 if it is ever added.
  window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
  function track(name, data) {
    try { window.va("event", { name: name, data: data || {} }); } catch (e) {}
    if (window.gtag) window.gtag("event", name, data || {});
  }

  // Ad cookies (GA4, Meta pixel): opt-in only. The choice is kept in localStorage, never in a cookie.
  var GA = document.body.getAttribute("data-ga") || "";
  var PX = document.body.getAttribute("data-pixel") || "";
  var GTM = document.body.getAttribute("data-gtm") || "";
  var CKEY = "dc_ad_consent";
  var notice = document.getElementById("cookie");
  function getChoice() { try { return localStorage.getItem(CKEY); } catch (e) { return null; } }
  function setChoice(v) { try { localStorage.setItem(CKEY, v); } catch (e) {} }
  function addScript(src) { var s = document.createElement("script"); s.async = true; s.src = src; document.head.appendChild(s); }
  var tagsLoaded = false;
  function loadTags() {
    if (tagsLoaded) return; tagsLoaded = true;
    window.dataLayer = window.dataLayer || [];
    if (GTM) {
      window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
      addScript("https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(GTM));
    }
    if (GA) {
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("js", new Date()); window.gtag("config", GA, { allow_google_signals: false, allow_ad_personalization_signals: false });
      addScript("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(GA));
    }
    if (PX && !window.fbq) {
      var f = window.fbq = function () { f.callMethod ? f.callMethod.apply(f, arguments) : f.queue.push(arguments); };
      f.push = f; f.loaded = true; f.version = "2.0"; f.queue = [];
      addScript("https://connect.facebook.net/en_US/fbevents.js");
      window.fbq("init", PX); window.fbq("track", "PageView");
    }
  }
  function showNotice() { if (notice) { notice.hidden = false; var b = notice.querySelector("button"); if (b) b.focus(); } }
  if (getChoice() === "yes" && (GA || PX || GTM)) loadTags();
  if (notice) {
    if ((GA || PX || GTM) && !getChoice()) notice.hidden = false;
    if (location.hash === "#cookies" && location.pathname !== "/privacy/") showNotice();
    notice.addEventListener("click", function (e) {
      var b = e.target.closest("[data-consent]"); if (!b) return;
      var yes = b.getAttribute("data-consent") === "yes";
      var was = getChoice();
      setChoice(yes ? "yes" : "no");
      notice.hidden = true;
      if (yes && (GA || PX || GTM)) loadTags();
      if (!yes && was === "yes") location.reload(); // drop tags that already loaded
    });
  }
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("[data-cookie-settings]")) showNotice();
  });

  // Mobile menu
  var toggle = document.querySelector("[data-menu]");
  var sheet = document.getElementById("sheet");
  if (toggle && sheet) {
    toggle.addEventListener("click", function () {
      var open = sheet.hasAttribute("hidden");
      if (open) sheet.removeAttribute("hidden"); else sheet.setAttribute("hidden", "");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "Close" : "Menu";
    });
  }

  // Phone clicks
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="tel:"]');
    if (a) track("click_to_call", { location: a.getAttribute("data-where") || "page", page: location.pathname });
  });

  // Listings type filter: hides cards whose type doesn't match; empty kind shows all.
  var lf = document.querySelector("[data-lfilter]");
  if (lf) {
    lf.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      var k = b.getAttribute("data-kind");
      lf.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      document.querySelectorAll(".lc").forEach(function (c) {
        var show = !k || (c.getAttribute("data-kind") || "").indexOf(k) === 0;
        if (show) c.removeAttribute("hidden"); else c.setAttribute("hidden", "");
      });
    });
  }

  // Lead forms
  document.querySelectorAll("form[data-form]").forEach(function (form) {
    var started = false;
    form.addEventListener("focusin", function () {
      if (!started) { started = true; track("form_start", { form: form.getAttribute("data-form") }); }
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var status = form.querySelector("[data-status]");
      form.querySelectorAll(".field.error").forEach(function (f) {
        f.classList.remove("error");
        var m = f.querySelector(".err"); if (m) m.remove();
      });
      var first = null;
      function fail(el, msg) {
        var f = el.closest(".field"); f.classList.add("error");
        var d = document.createElement("p"); d.className = "err"; d.id = el.id + "-err"; d.textContent = msg;
        f.appendChild(d); el.setAttribute("aria-describedby", d.id); el.setAttribute("aria-invalid", "true");
        if (!first) first = el;
      }
      form.querySelectorAll("[required]").forEach(function (el) {
        el.removeAttribute("aria-invalid");
        if (!el.value.trim()) fail(el, "Enter " + (el.getAttribute("data-what") || "this") + ".");
      });
      var email = form.querySelector('input[type="email"]');
      if (email && email.value.trim() && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) fail(email, "Enter a valid email address.");
      var phone = form.querySelector('input[name="phone"]');
      if (phone && email && !phone.value.trim() && !email.value.trim()) fail(phone, "Enter a phone number or an email address.");
      if (first) { first.focus(); return; }

      var data = { form: form.getAttribute("data-form"), page: location.pathname };
      new FormData(form).forEach(function (v, k) { data[k] = v; });
      var sms = form.querySelector('input[name="sms_consent"]');
      data.sms_consent = !!(sms && sms.checked);

      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      status.className = "form-status"; status.textContent = "Sending…";
      fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
        .then(function () {
          track("generate_lead", { form: data.form });
          var done = document.createElement("div");
          done.className = "form-done"; done.setAttribute("tabindex", "-1");
          done.innerHTML = "<h3>Sent to KC</h3><p>KC’s office has it and will reach you at the number or email you gave. If it can’t wait, call <a href=\"tel:" + TEL + "\">" + PHONE + "</a>.</p>";
          form.replaceWith(done); done.focus();
        })
        .catch(function () {
          btn.disabled = false;
          status.className = "form-status bad";
          status.innerHTML = "That didn’t go through. Please call <a href=\"tel:" + TEL + "\">" + PHONE + "</a>.";
        });
    });
  });

  // "Where KC works" slideshow: loads the other photos once the section is near, then fades every 6 seconds.
  // Visitors who ask for reduced motion start on a still photo and can press Play.
  document.querySelectorAll("[data-slides]").forEach(function (box) {
    var band = box.parentNode, imgs = Array.prototype.slice.call(box.querySelectorAll("img"));
    var place = band.querySelector("[data-slide-place]"), toggle = band.querySelector("[data-slide-toggle]");
    if (imgs.length < 2 || !toggle || !("IntersectionObserver" in window)) return;
    var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var at = 0, playing = !calm, near = false, timer = null;
    function load(img) {
      if (!img.hasAttribute("data-src")) return;
      img.srcset = img.getAttribute("data-srcset"); img.src = img.getAttribute("data-src");
      img.removeAttribute("data-src"); img.removeAttribute("data-srcset");
    }
    function next() {
      var to = (at + 1) % imgs.length, img = imgs[to];
      load(img);
      if (!img.complete || !img.naturalWidth) return; // not ready yet: keep this photo and try again next time
      imgs[at].classList.remove("is-on"); img.classList.add("is-on"); at = to;
      place.textContent = img.getAttribute("data-place");
      load(imgs[(at + 1) % imgs.length]);
    }
    function sync() {
      clearInterval(timer); timer = null;
      if (playing && near) { load(imgs[(at + 1) % imgs.length]); timer = setInterval(next, 6000); }
      toggle.textContent = playing ? "Pause slideshow" : "Play slideshow";
    }
    toggle.hidden = false;
    toggle.addEventListener("click", function () { playing = !playing; sync(); });
    new IntersectionObserver(function (en) { near = en[en.length - 1].isIntersecting; sync(); }, { rootMargin: "200px" }).observe(band);
    sync();
  });
})();
