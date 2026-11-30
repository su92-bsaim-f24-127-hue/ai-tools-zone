# Merge plan — AI Tools Zone PRs (prepared 29 Nov 2026)

Owner merges each PR separately on GitHub. Nothing here merges automatically.
Base at preparation time: main `2dfa845`, 117 pages.

## Page-count reconciliation (round 4, verified by building each combination)

| Step | PR | Base | Pages before | Pages after | New pages |
|---|---|---|---|---|---|
| 1 | #57 ratings removal | main 2dfa845 | 117 | 117 | none |
| 2 | #53 homepage brief | step 1 | 117 | 117 | none |
| 3 | #58 contract derivation | step 2 | 117 | 117 | none |
| 4 | #54 refund policy | step 3 | 117 | 118 | /refund-policy/ |
| 5 | #52 December deals | step 4 | 118 | 119 | /blog/december-ai-tools-deals-pakistan/ |
| 6 | #55 homepage rating | step 5 | 119 | 119 | none — zero source change after #57; close as superseded |
| 7 | #56 Claude warranty | step 6 | 119 | 119 | none |
| 8 | #41 Descript guide | step 7 | 119 | 120 | /blog/descript-price-in-pakistan/ |
| 9 | #40 video generators | step 8 | 120 | 120 | none (guide refresh) |

Why round 3 seemed inconsistent: the #58 simulation applied #52's sources to
main alone (117 + 1 = 118), while this plan merges #52 after #54
(118 + 1 = 119). Both are correct — different bases, no counting error.
Verified directly: main+#54 = 118, main+#52 = 118, main+#54+#52 = 119.

## Recommended order (round 4 simulation: this order beats #58-last)

**#57 → #53 → #58 → #54 → #52 → close #55 → #56 → #41 → #40**
(#47 Copilot note merges cleanly at any point; no page change.)

Simulated locally end-to-end (real git merges, gates after every step:
build + test_seo_build + test_growth + audit_seo all pass at every step,
final state 120 pages). #58 early wins because every later contract edit
becomes a mechanical "drop it" instead of a manual recount, and its
audit_seo.py future-date check merges cleanly with #54's identical check
(verified: exactly one copy after both).

### Expected conflicts and resolutions per step

1. **#57** — clean merge (verified).
2. **#53** — possible small conflict in build_site.py (footer wording vs
   #57's edits) + generated files. Resolve: keep "Independent store"
   wording; regenerate generated files with `python3 build_site.py`.
3. **#58** — clean merge at this position (verified).
4. **#54** — conflicts: `data/seo-contract.json` (drop the PR's edit:
   `git checkout --ours data/seo-contract.json`) and `data/page-state.json`
   (regenerate). audit_seo.py auto-merges; the future-date check appears
   exactly once. After: 118 pages.
5. **#52** — conflict: `data/seo-contract.json` only (drop it the same
   way). After: 119 pages.
6. **#55** — do not merge; close as superseded by #57 (verified: merging
   it after #57 changes zero source lines).
7. **#56** — clean merge (verified). After: 119 pages.
8. **#41** — conflicts: `data/blog-content.json` (union: keep all current
   articles + add the Descript entry) and `data/seo-contract.json` (drop).
   After: 120 pages.
9. **#40** — conflict: `data/blog-content.json` (take the branch's
   best-ai-video-generators-pakistan entry, keep everything else).
   After: 120 pages.
   NOTE: #40's branch currently has red CI from stale committed data
   (page-state 112 routes vs contract 114) left by its old base. Before
   merging, push the corrected seo-contract.json (prepared:
   goal hidden_files/ci-fix-40/seo-contract.json = current main's version)
   to the branch, or let the merge + rebuild resolve it — the contract
   derivation in #58 removes this failure class afterwards.

General rule for generated files (HTML, sitemap.xml, data/page-state.json,
llms*.txt): never hand-resolve — take either side, then run
`python3 build_site.py` and the gates; the build regenerates them.

## After each merge

- Confirm the GitHub Pages build for the merge commit succeeds; if a Pages run
  fails but the live site already serves the new build, do NOT re-run it.
- Spot-check the changed page live, then follow SEO_POST_DEPLOY_CHECKLIST.md
  once after the final merge of the batch.
