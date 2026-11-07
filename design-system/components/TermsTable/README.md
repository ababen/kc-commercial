# TermsTable
The per-auction terms block for the detail page: label and value rows with optional notes, a deadline row in signal, and a disclosure note underneath.

**Provide:** `rows` (`label`, `value`, optional `note`, `deadline: true` for the qualification cutoff) and `note` (the disclosure). Rows with an empty `value` are dropped automatically, so pass every term and let unapproved ones fall away.

**Use** once per auction detail page, under the title and above How to bid. **Don't** write "TBD" or "Call for details" in a value; omit the row. Don't put the reserve amount in the table unless the auction is advertised with it.
