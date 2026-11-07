# InquiryForm
The one inquiry form for every door, tagged by role so the CRM can route it: name, email, phone, role, message, consent line.

**Provide:** `title`, `messageLabel` and `messagePlaceholder` for the door ("Property and timing" for sellers, "Event date and venue" for nonprofits), `buttonLabel`, and `onSubmit(values)` which posts to the CRM. Override `roles` to narrow the list on a partner page.

**Use** on Sell, Partners, Benefit auctions, and each auction detail page (as "Ask a question"). **Don't** add file uploads, ID fields, proof-of-funds or wire details: those go through the auction platform's secure workflow only. Don't remove the consent line.
