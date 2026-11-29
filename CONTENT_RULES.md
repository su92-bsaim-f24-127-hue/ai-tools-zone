# Content rules for new articles (adopted 29 Nov 2026, round 4)

Applies to any article with `datePublished` on or after 2026-11-29.
Enforced by `audit_seo.py` (content-rules block); the build fails on a breach.

1. **Primary sources.** A vendor price, plan name or tax rate may only be
   stated when the article's `references` include a primary source: the
   vendor's own pricing/docs page, or fbr.gov.pk for tax rates. Deal
   roundups are not primary sources — roundup-only offers must be labelled
   "reported in deal roundups" in the text and carry no end date.
2. **No future dates.** `datePublished` / `dateModified` must never be later
   than the build date (also enforced for sitemap `lastmod`).
3. **Catalog is the single source of truth.** Any warranty, price or
   duration stated for a product AI Tools Zone sells must match
   `data/catalog.json` exactly. If the catalog is wrong, fix the catalog
   (owner-approved) — never let an article contradict it.
4. **Sales need dates and a source.** A sale or discount claim must state a
   start or end date and cite the source in `references`. No invented
   promotions, no "sale" framing for the store's everyday prices.
5. **No ratings without provenance.** Rating/review markup (schema or
   visible) is forbidden while `data/reviews-provenance.md` is missing.
   That file may only be created from real, owner-confirmed buyer reviews.
6. **Never invent** prices, tiers, quotas, tax rates, deadlines, review
   counts or trust numbers. A missing fact is written as neutral wording
   plus a `TODO(owner)` entry in OWNER_INPUT_NEEDED.md.
