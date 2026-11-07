# AuctionCard
A listing tile for grids: image with status chip, county and type eyebrow, serif title, meta line, brass date, approved terms, and up to two actions.

**Provide:** `title`, `status`, `eyebrow` ("MARTIN COUNTY · COMMERCIAL"), `meta` (size and address), `date` for upcoming/live or `soldDate` for sold, `image` (3:2), and `primaryAction`/`secondaryAction`. Pass `terms` only when the terms are approved for that auction; the line is omitted otherwise.

**Use** in Upcoming auctions, Results, and the homepage featured row; brokerage listings use the same card with the eyebrow set to "FOR SALE" or "FOR LEASE" and `date` omitted. **Don't** show a reserve or premium in `terms` that KC has not approved, and don't let `primaryAction` imply bidder approval: it links to the registration page, not to a bid.
