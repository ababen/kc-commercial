# Handoff: GoHighLevel inbound webhook for DanielCommercial.com leads

For an agent with GoHighLevel (GHL) access. Goal: every website form submission becomes a GHL contact with the right tags and custom fields, an opportunity in the Commercial Leads pipeline, an internal alert, and an instant auto-reply. When done, return the webhook URL so it can be added to Vercel.

## Context

- Business: Daniel Commercial, a team at Chapman Commercial Real Estate, Stuart, FL. Broker: KC (Karlin) Daniel. Main line (772) 732-0206.
- GHL location ID: `3ReKgV0SjvjeXuZ6EJq6`.
- The website never calls GHL directly. Forms post to `/api/lead` on the site (code: `api/lead.js` in `ababen/kc-commercial`), which validates and then POSTs one JSON object to the GHL webhook URL stored in the Vercel env var `GHL_WEBHOOK_URL`.
- Content-Type is `application/json`. One lead per request. No auth header is sent; the webhook URL itself is the secret, so don't paste it anywhere public.
- The endpoint rejects anything without a name plus a phone or email, and drops spam (honeypot), so GHL receives only real submissions.

## Payload (every request has every key)

| Key | Type | Example | Notes |
| --- | --- | --- | --- |
| `name` | string | `Jane Smith` | Full name in one field. Required. Split into first/last in GHL if needed (first word = first name). |
| `phone` | string | `(772) 555-0142` | As typed. Phone or email is always present. |
| `email` | string | `jane@example.com` | Empty string if not given. |
| `property_address` | string | `2201 SE Commerce Ave, Stuart` | Empty for forms without an address. |
| `role` | string | `Executor or trustee` | Values listed below. May be empty. |
| `form` | string | `Price range request` | Which form sent it. Values listed below. |
| `page` | string | `/lander/` | Site path the form was on. |
| `message` | string | free text | Up to 2,000 chars. Empty on the lander. |
| `sms_consent` | boolean | `true` | True only if the visitor ticked the separate, unchecked SMS box. |
| `source` | string | `DanielCommercial.com` | Constant. |
| `submitted_at` | string | `2026-11-18T20:27:18.727Z` | ISO 8601, UTC. |
| `tags` | string[] | `["Website lead", "Form: Price range request", "Role: Executor or trustee"]` | Always starts with `Website lead`. `Role:` tag omitted when role is empty. |
| `fields` | object | `{}` | Any extra form fields, string to string. Usually empty. |

### `form` values

| Value | Where it comes from |
| --- | --- |
| `Price range request` | Lander (`/lander/`), the main form going forward |
| `seller-hero` | Existing site homepage valuation form |
| `seller` | Existing site Sell page, "Get a written valuation" |
| `listing:<slug>` | Existing site listing pages, flyer or tour request |
| `lease` | Lease page |
| `investor` | Investors page, deal sheets |
| `distressed` | Distressed page |
| `partner` | Attorneys/CPAs/banks page, referrals and lunch-and-learns |
| `about`, `contact` | General messages |
| `auction-alerts` | Auction alert sign-up |
| `benefit` | Benefit auction availability check |

### `role` values

Lander: `The owner`, `Executor or trustee`, `A partner`, `Lender`, `Attorney`, `CPA or fiduciary`, `Buyer or 1031 investor`.
Existing site: `Property owner`, `Buyer / investor`, `Tenant`, `Attorney`, `CPA / fiduciary`, `Bank / lender`, `Broker`, `Nonprofit`.

### Sample request

```json
{
  "name": "Jane Smith",
  "phone": "(772) 555-0142",
  "email": "jane@example.com",
  "property_address": "1200 SE Example Blvd, Stuart, FL",
  "role": "Executor or trustee",
  "form": "Price range request",
  "page": "/lander/",
  "message": "",
  "sms_consent": false,
  "source": "DanielCommercial.com",
  "submitted_at": "2026-11-18T20:27:18.727Z",
  "fields": {},
  "tags": ["Website lead", "Form: Price range request", "Role: Executor or trustee"]
}
```

## Build it

### 1. Custom contact fields

Create these in Settings > Custom Fields (folder "Website lead"), if they don't already exist:

| Field name | Type | Maps from |
| --- | --- | --- |
| Website Form | Single line | `form` |
| Website Role | Single line (or dropdown with the role values above) | `role` |
| Property Address (Inquiry) | Single line | `property_address` |
| Inquiry Message | Multi-line | `message` |
| Lead Page | Single line | `page` |
| Lead Source Site | Single line | `source` |
| Lead Submitted At | Single line (or date) | `submitted_at` |
| SMS Consent (Website) | Checkbox or Yes/No | `sms_consent` |
| Extra Form Fields | Multi-line | `fields` (store as text) |

Use the contact's built-in Full Name (or First/Last), Phone and Email for `name`, `phone`, `email`.

### 2. Workflow

Automation > Workflows > Create workflow > Start from scratch. Name: **Website lead – DanielCommercial.com**.

1. **Trigger: Inbound Webhook.** Copy the URL it shows.
2. **Capture a sample.** Send the sample request above to that URL (curl below), then click "Fetch sample request" in the trigger so the fields can be mapped.
   ```bash
   curl -X POST "<WEBHOOK_URL>" -H "Content-Type: application/json" -d @sample.json
   ```
3. **Action: Create/Update Contact.** Match on email, then phone. Map `name`, `phone`, `email` and every custom field in step 1. Don't overwrite a non-empty email or phone with an empty one.
4. **Action: Add Tags.** Add each item from `tags`. If the action can't take an array, add `Website lead` plus `Form: {{form}}` and `Role: {{role}}` (skip the role tag when role is empty).
5. **Action: SMS consent.** If `sms_consent` is true, set the contact's SMS/DND preference to allow SMS and add tag `SMS opt-in (website)`. If false, leave SMS DND as it is. Never mark SMS consent from any other field.
6. **Action: Create/Update Opportunity.** Pipeline **Commercial Leads**, stage **New Lead**. Name: `{{name}} – {{form}}`. Source: `DanielCommercial.com`. Add `property_address` to the opportunity name or notes when present.
7. **Action: Internal notification** (email and/or app) to KC's team: name, phone, email, role, form, property address, message, page. Subject: `New website lead: {{name}} ({{form}})`. Add a task "Call back today" assigned to KC's team.
8. **Action: Email auto-reply** to the contact when email is present. Suggested copy below.
9. **Action: SMS auto-reply** only inside an If/Else branch where `sms_consent` is true and phone is present.
10. Publish the workflow.

### Auto-reply copy

Email subject: `We have your request`

> Thanks for reaching out. KC Daniel's office has your request and will call you at the number you gave. If it's urgent, call (772) 732-0206.
>
> Daniel Commercial · Chapman Commercial Real Estate, Inc.
> 100 SW Albany Ave, Suite PH, Stuart, FL 34994

SMS (consented contacts only):

> Daniel Commercial: we got your request and KC's office will call you shortly. Urgent? (772) 732-0206. Reply STOP to opt out.

Don't put prices, the buyer's premium, or promises about value or timing in either message. If the request is a price range, don't call it free and don't call it an appraisal.

## Test

Send three requests to the webhook URL and confirm each result in GHL:

1. The sample above. Expect: contact created, tags `Website lead`, `Form: Price range request`, `Role: Executor or trustee`, custom fields filled, opportunity in Commercial Leads / New Lead, internal alert, email auto-reply, **no** SMS.
2. Same, with `"sms_consent": true` and `"email": ""`. Expect: contact updated by phone, SMS opt-in tag, SMS auto-reply, no email reply.
3. A legacy form: `{"name":"Old Form","phone":"(772) 555-0100","email":"old@example.com","property_address":"","role":"Bank / lender","form":"distressed","page":"/distressed/","message":"Non-performing note on a retail strip.","sms_consent":false,"source":"DanielCommercial.com","submitted_at":"2026-11-18T21:00:00.000Z","fields":{},"tags":["Website lead","Form: distressed","Role: Bank / lender"]}`. Expect: message saved, opportunity created.

Delete the test contacts and opportunities afterwards.

## Return

- The webhook URL, sent privately. It goes into Vercel as `GHL_WEBHOOK_URL` for Production and Preview.
- Screenshots or a short note confirming the three tests passed.
- Anything you couldn't map, and why.
