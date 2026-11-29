# PR descriptions — ready to paste (prepared 29 Nov 2026)

## 1. chore/guardrails-clean (NEW PR)

- **Push first:** `git push -u origin chore/guardrails-clean`
- **Compare URL:** https://github.com/su92-bsaim-f24-127-hue/ai-tools-zone/compare/main...chore/guardrails-clean
- **Title:** Round 4 guardrails: live verification script, content rules, owner input form
- **Body:**

Adds the round-4 guardrails (no site content changes):

- `scripts/verify_live.py` — post-deploy checker. Takes a base URL and
  prints PASS/FAIL for: ratings remnants on the homepage + product pages,
  every WhatsApp link pointing to wa.me/923430173923, homepage title vs
  repo + one H1 per page, sitemap/robots 200 and every sitemap URL 200,
  no future dates anywhere, /refund-policy/ <-> /terms/ cross-links, and
  no "Direct Settlement" card on the homepage. Run:
  `python3 scripts/verify_live.py https://aitoolszone.tech`
  Reference run on the fully merged local simulation: 7/7 PASS (its first
  run caught a merge that had silently not applied — run it after every
  deploy).
- `CONTENT_RULES.md` + an audit_seo.py check (`content_rules_errors`):
  articles published on/after 2026-11-29 fail the build when they state a
  tax rate without an fbr.gov.pk source, a vendor price without a primary
  reference, a warranty that conflicts with the catalog, or a "% off"
  claim without an end date and source. Future dates and
  ratings-without-provenance were already enforced.
- `OWNER_INPUT_NEEDED.md` — the fill-in form for the 12 facts only the
  owner can state (Gamma price, DeepSeek definition, Veo duration,
  Leonardo/Replit credit periods, LinkedIn plan type, Copilot tier,
  Claude warranty, refund window, Cyber Monday deal, ratings provenance,
  Cursor plan), each mapped to the page where the placeholder appears.

Verified on main: 117 pages, build + test_seo_build + audit_seo (0 errors)
pass. Recommended merge position: LAST in the current merge run (after
PR #40) — the script is run from this branch locally during the run, and
merging last avoids re-conflicting audit_seo.py at every step. If it
merges after PR #58, the audit will contain two equivalent content-rules
blocks (this function and #58's inline block); remove either one in a
follow-up — both check the same rules and pass.

## 2. chore/derive-page-contract — PR #58 already open (docs update only)

- **Push the docs commit:** in the work-58docs worktree:
  `git push origin HEAD:chore/derive-page-contract`
  (adds commit ce79394: round-4 MERGE_PLAN.md with the count table, the
  recommended order #57 → #53 → #58 → #54 → #52 → close #55 → #56 → #41 →
  #40 with expected conflicts, and the verify_live step in
  SEO_POST_DEPLOY_CHECKLIST.md)
- No new PR needed; PR #58's body already covers the change. Optionally
  append to its body: "MERGE_PLAN.md updated in round 4 with the verified
  page-count table and the recommended merge order (this PR third)."

## 3. sim/order-b — DO NOT PUSH

Local simulation branch only (22 commits: the full test merge of every
open PR). It exists as evidence for the merge plan and as the tree the
verification script was run against. Never push or merge it; delete with
`git branch -D sim/order-b` once the real merges are done.

## 4. chore/round4-guardrails — superseded, do not push

The original round-4 branch (descends from the simulation tree, 26
commits). Replaced by `chore/guardrails-clean` (item 1), which carries
the same four files as a single commit on current main. Delete locally:
`git branch -D chore/round4-guardrails`.

## Safety note

None of these pushes affects the live site. GitHub Pages deploys only
from `main`; branches and PRs change nothing until the owner merges.
