# Merge plan — AI Tools Zone PRs (prepared 29 Nov 2026)

Owner merges each PR separately on GitHub. Nothing here merges automatically.
Base at preparation time: main `2dfa845`, 117 pages.

## Recommended order (confirmed by owner 29 Nov 2026)

Page counts are canonical pages after that step merges.

1. **Ratings PR** — "Remove unverified ratings and reviews"
   (fix/remove-unverified-ratings). After merge: **117 pages** (no route change).
2. **PR #53** — homepage brief rebuilt. After merge: **117 pages**.
3. **PR #54** — /refund-policy/ page. After merge: **118 pages**.
4. **PR #52** — December deals article. After merge: **119 pages**.
5. **PR #55** — homepage rating removal only. After merge: **119 pages**.
   NOTE: if the ratings PR (step 1) merged first, #55 has nothing left to
   change — close it as superseded instead of merging.
6. **PR #56** — Claude warranty consistency. After merge: **119 pages**.
7. **Contract-derivation PR** — "Derive page contract from build output".
   After merge: **119 pages** (no route change). From this point the page
   count is derived from the generated sitemap; no PR needs a manual
   seo-contract.json count edit again. If #52/#54 contract edits already
   landed, this PR's version of data/seo-contract.json (slug guard only)
   replaces them.
8. **PR #41** — Descript price guide (rebased onto main 2dfa845, 29 Nov).
   After merge: **120 pages**. Drop its seo-contract.json edit if the
   contract-derivation PR has already merged.
9. **PR #40** — Best AI video generators refresh (rebased onto main
   2dfa845, 29 Nov). After merge: **120 pages** (no route change).

PR #47 (Copilot AI Credits note) is small and merges cleanly at any point;
it changes no page count.

## After each merge

- Confirm the GitHub Pages build for the merge commit succeeds; if a Pages run
  fails but the live site already serves the new build, do NOT re-run it.
- Spot-check the changed page live, then follow SEO_POST_DEPLOY_CHECKLIST.md
  once after the final merge of the batch.
