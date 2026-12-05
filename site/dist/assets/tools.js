// Investor calculators: cap rate and lease cost. Loaded only on /tools/ pages. Runs in the browser; sends nothing.
// Results update as the visitor types and are announced politely by the aria-live region around them.
(function () {
  var usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  var usd2 = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: 2 });
  function pct(x) { return (x * 100).toFixed(2) + "%"; }
  function val(form, id) {
    var el = form.querySelector("#" + id);
    var v = parseFloat(el && el.value);
    return isFinite(v) ? v : NaN;
  }
  function out(form, key, text) { var el = form.querySelector('[data-out="' + key + '"]'); if (el) el.textContent = text; }
  function clear(form, keys) { keys.forEach(function (k) { out(form, k, "–"); }); }

  function cap(form) {
    var keys = ["egi", "noi", "cap", "val"];
    var rent = val(form, "cr-rent"), other = val(form, "cr-other") || 0, vac = val(form, "cr-vac") || 0;
    var exp = val(form, "cr-exp") || 0, price = val(form, "cr-price"), target = val(form, "cr-target");
    out(form, "msg", "");
    if (!(rent >= 0)) { clear(form, keys); out(form, "msg", "Enter the gross annual rent."); return; }
    if (vac < 0 || vac >= 100) { clear(form, keys); out(form, "msg", "Vacancy has to be between 0 and 99%."); return; }
    var egi = (rent + other) * (1 - vac / 100);
    var noi = egi - exp;
    out(form, "egi", usd.format(egi));
    out(form, "noi", usd.format(noi));
    out(form, "cap", price > 0 ? pct(noi / price) : "Enter a price");
    out(form, "val", target > 0 ? usd.format(noi / (target / 100)) : "Enter a target");
    if (noi <= 0) out(form, "msg", "Expenses are higher than income, so there is no positive cap rate.");
  }

  function lease(form) {
    var keys = ["m1", "sf1", "total", "avg"];
    var sf = val(form, "lc-sf"), base = val(form, "lc-base"), nnn = val(form, "lc-nnn") || 0;
    var term = Math.round(val(form, "lc-term")), esc = val(form, "lc-esc") || 0, free = Math.round(val(form, "lc-free") || 0);
    var table = form.querySelector('[data-out="table"]');
    out(form, "msg", "");
    if (!(sf > 0) || !(base >= 0)) { clear(form, keys); table.innerHTML = ""; out(form, "msg", "Enter the size and the base rent."); return; }
    if (!(term >= 1 && term <= 30)) { clear(form, keys); table.innerHTML = ""; out(form, "msg", "Enter a term from 1 to 30 years."); return; }
    free = Math.max(0, Math.min(free, term * 12));
    var total = 0, rows = [], freeLeft = free;
    for (var y = 1; y <= term; y++) {
      var rate = base * Math.pow(1 + esc / 100, y - 1);
      var baseYear = rate * sf, nnnYear = nnn * sf;
      var freeMonths = Math.min(12, freeLeft); freeLeft -= freeMonths;
      var baseDue = baseYear * (12 - freeMonths) / 12;
      var year = baseDue + nnnYear;
      total += year;
      rows.push([y, rate, freeMonths, year]);
    }
    var first = rows[0][3];
    out(form, "m1", usd.format(first / 12));
    out(form, "sf1", usd2.format(first / sf));
    out(form, "total", usd.format(total));
    out(form, "avg", usd2.format(total / sf / term));
    var html = '<div class="calc-wrap"><table><caption>Year by year</caption><thead><tr><th scope="col">Lease year</th>' +
      '<th scope="col">Base rent per SF</th><th scope="col">Free months</th><th scope="col">Total for the year</th></tr></thead><tbody>';
    rows.forEach(function (r) {
      html += "<tr><th scope=\"row\">" + r[0] + "</th><td>" + usd2.format(r[1]) + "</td><td>" + r[2] + "</td><td>" + usd.format(r[3]) + "</td></tr>";
    });
    table.innerHTML = html + "</tbody></table></div>";
  }

  document.querySelectorAll("form[data-calc]").forEach(function (form) {
    var run = form.getAttribute("data-calc") === "cap" ? cap : lease;
    form.addEventListener("input", function () { run(form); });
    form.addEventListener("submit", function (e) { e.preventDefault(); run(form); });
    run(form);
    var used = false;
    form.addEventListener("input", function () {
      if (used) return; used = true;
      try { window.va && window.va("event", { name: "calculator_use", data: { tool: form.getAttribute("data-calc") } }); } catch (e) {}
      if (window.gtag) window.gtag("event", "calculator_use", { tool: form.getAttribute("data-calc") });
    });
  });
})();
