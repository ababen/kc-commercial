# StatusChip
The auction status vocabulary, in its fixed order: Upcoming, Live, Under contract, Sold, Withdrawn.

**Provide:** `status` (`upcoming | live | contract | sold | withdrawn`). The word is rendered for you; pass `children` only to localize it.

**Use** on every AuctionCard media area and at the top of every auction detail page. Live is the only filled chip (brass); the rest are outlined. **Don't** invent states ("Coming soon", "Hot"), don't use the chip for non-auction statuses, and never rely on its color alone: the word is the cue.
