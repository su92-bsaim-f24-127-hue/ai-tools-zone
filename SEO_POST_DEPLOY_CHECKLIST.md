# Post-deploy SEO checklist — owner steps (prepared 29 Nov 2026)

Run once after a batch of merges is live on https://aitoolszone.tech.

## Search Console (account: aitoolszone01@gmail.com, property: aitoolszone.tech)

1. **Sitemaps**: Settings → Sitemaps — confirm `sitemap.xml` was re-fetched
   after the deploy; if the "Last read" date is older than the deploy,
   resubmit `https://aitoolszone.tech/sitemap.xml`.
2. **URL Inspection** — inspect these three and confirm "URL is on Google"
   (or request indexing if the crawl predates the deploy):
   - Homepage: https://aitoolszone.tech/
   - One product page, e.g. https://aitoolszone.tech/products/chatgpt-plus/
   - Refund policy: https://aitoolszone.tech/refund-policy/
3. **Enhancements / Merchant listings**: check for new errors after the
   ratings removal. Expected: "Missing field aggregateRating / review"
   items may appear as optional warnings — that is the intended state
   (ratings were removed deliberately on 29 Nov 2026); errors about price,
   availability, return policy or shipping are NOT expected — report those.
4. The robots.txt "Rule ignored by Googlebot (line 3)" warning for the
   Content-Signal line is expected and harmless — ignore it (decided
   17 Nov 2026).

## Rich Results Test (https://search.google.com/test/rich-results)

5. Test the homepage and one product page. Expected: Product snippets
   valid WITHOUT aggregateRating/review; BreadcrumbList valid; no errors.

## A few days later

6. **Core Web Vitals** (Search Console → Experience): check for new
   "Poor" URLs after the deploys; compare against the previous period.
7. **Performance report**: watch daily impressions (the headline metric)
   for the pillar page and the newest articles.

## PageSpeed Insights (after deploy)

8. Run https://pagespeed.web.dev/ on the homepage and one product page
   (e.g. /products/chatgpt-plus/) and record the mobile scores here:
   - Homepage — Performance: ___ Accessibility: ___ Best Practices: ___ SEO: ___
   - Product page — Performance: ___ Accessibility: ___ Best Practices: ___ SEO: ___
   (Lighthouse could not run on the agent's machine — no Chrome/runner —
   so these are owner-run, after deploy.)

## Offline validation already done by the agent (29 Nov 2026)

- All 117 live pages' JSON-LD parses; 32 Product nodes carry name, price
  and currency; zero aggregateRating/review markup anywhere (ratings build).
- Note: 52 Product-schema warnings exist only inside the repo's
  `staging/catalog-expansion/` drafts (not live pages, not in the sitemap).
