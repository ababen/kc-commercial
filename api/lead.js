// Vercel Function: POST /api/lead
// Receives website form submissions and forwards them to a GoHighLevel inbound webhook.
// Set GHL_WEBHOOK_URL in the Vercel project (Production and Preview). The URL stays server-side.
//
// GoHighLevel side: Automation > Workflows > new workflow > trigger "Inbound Webhook",
// map the fields below to a contact, add tags, create/update the opportunity in
// pipeline "Commercial Leads" stage "New Lead", and send the instant email auto-reply.

const MAX = 500;
const clean = (v, n = MAX) => (typeof v === "string" ? v.replace(/\s+/g, " ").trim().slice(0, n) : "");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ ok: false, error: "method_not_allowed" });
  }

  let body = req.body || {};
  if (typeof body === "string") {
    try { body = JSON.parse(body); } catch (e) { body = {}; }
  }

  // Honeypot: bots fill hidden fields. Pretend success, send nothing.
  if (clean(body.company_website)) return res.status(200).json({ ok: true });

  const lead = {
    name: clean(body.name, 120),
    phone: clean(body.phone, 40),
    email: clean(body.email, 160),
    property_address: clean(body.property_address || body.property, 240),
    role: clean(body.role, 60),
    form: clean(body.form, 60) || clean(body.interest, 60) || "Website form",
    page: clean(body.page, 200),
    message: clean(body.message, 2000),
    sms_consent: body.sms_consent === true || body.sms_consent === "yes" || body.sms_consent === "on",
    source: "DanielCommercial.com",
    submitted_at: new Date().toISOString(),
  };
  // Keep any other form fields (older site forms send extra ones) under "fields".
  const known = new Set(Object.keys(lead).concat(["company_website", "submitted_at", "property", "interest"]));
  lead.fields = {};
  Object.keys(body).slice(0, 40).forEach((k) => { if (!known.has(k)) lead.fields[clean(k, 60)] = clean(String(body[k]), 1000); });
  lead.tags = ["Website lead", "Form: " + lead.form].concat(lead.role ? ["Role: " + lead.role] : []);

  if (!lead.name || (!lead.phone && !lead.email)) {
    return res.status(400).json({ ok: false, error: "name_and_phone_or_email_required" });
  }

  const url = process.env.GHL_WEBHOOK_URL;
  if (!url) return res.status(503).json({ ok: false, error: "not_configured" });

  try {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lead),
    });
    if (!r.ok) return res.status(502).json({ ok: false, error: "upstream_" + r.status });
    return res.status(200).json({ ok: true });
  } catch (e) {
    return res.status(502).json({ ok: false, error: "upstream_unreachable" });
  }
};
