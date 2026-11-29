# Merge runbook — AI Tools Zone (prepared 29 Nov 2026)

Order: **#57 → #53 → #58 → #54 → #52 → close #55 → #56 → #41 → #40 →
guardrails**. Owner merges each PR on GitHub; nothing here merges itself.
Base: main `2dfa845`, 117 pages.

**After every merge:** wait for the GitHub Pages build to finish, then run
from any checkout of the guardrails branch:

```
python3 scripts/verify_live.py https://aitoolszone.tech
```

**STOP RULE: if any check differs from the "expected" column for that
step, stop. Do not merge the next PR. Investigate first.** A failed Pages
run does not always mean a stale site — verify the live page before
re-running anything, and never re-run an old Pages run.

Expected verify_live results by stage (checks: a ratings, b WhatsApp,
c title/H1, d sitemap+URLs, e future dates, f refund↔terms, g no
"Direct Settlement"):

| Stage | a | b | c | d | e | f | g |
|---|---|---|---|---|---|---|---|
| Before any merge (today) | FAIL | PASS | PASS | PASS | PASS | FAIL | FAIL |
| After #57 | PASS | PASS | PASS | PASS | PASS | FAIL | FAIL |
| After #53 | PASS | PASS | PASS | PASS | PASS | FAIL | PASS |
| After #58 | PASS | PASS | PASS | PASS | PASS | FAIL | PASS |
| After #54 | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| After #52, #56, #41, #40, guardrails | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

(f fails until #54 simply because /refund-policy/ does not exist yet.)

## Steps

### 1. PR #57 — Remove unverified ratings and reviews
- UI: open the PR → Merge pull request → Confirm.
- Expected conflicts: none (verified in simulation).
- Pages after: **117**. Verify: stage row "After #57".

### 2. PR #53 — Homepage brief rebuilt
- UI: Merge. If GitHub reports a conflict in build_site.py (footer
  wording vs #57), resolve keeping "Independent store" and the
  ai-tools-for-business link; regenerate generated files rather than
  hand-editing them.
- Pages after: **117**. Verify: (g) now PASSes.

### 3. PR #58 — Derive page contract from build output
- Before merging, push the round-4 docs commit to its branch:
  `git push origin HEAD:chore/derive-page-contract` (from work-58docs).
- UI: Merge. Expected conflicts: none at this position (verified).
- Pages after: **117**. From here on, page counts are derived — no PR
  needs a manual seo-contract.json count edit.

### 4. PR #54 — /refund-policy/ page
- Expected conflicts: `data/seo-contract.json` → keep main's version
  (the derived slug-guard format); `data/page-state.json` → either side,
  the Pages build regenerates it. audit_seo.py auto-merges (the
  future-date check must appear exactly once — it did in simulation).
- Pages after: **118**. Verify: (f) now PASSes — all 7 checks green from
  here on.

### 5. PR #52 — December deals article
- Expected conflict: `data/seo-contract.json` only → keep main's version.
- Pages after: **119**. Verify: all PASS.

### 6. PR #55 — close, do not merge
- Superseded by #57 (verified: merging it after #57 changes zero source
  lines). UI: Close pull request with comment "Superseded by #57".
- Pages after: **119**.

### 7. PR #56 — Claude warranty consistency
- Expected conflicts: none (verified). Pages after: **119**. Verify: all PASS.

### 8. PR #41 — Descript price guide
- Expected conflicts: `data/blog-content.json` → union (keep all current
  articles, add the Descript entry); `data/seo-contract.json` → keep
  main's version.
- Pages after: **120**. Verify: all PASS.

### 9. PR #40 — Best AI video generators refresh
- CI fix already on the branch (commit 8dd4513, contract synced to 117;
  all five CI commands verified exit 0). Expected conflict:
  `data/blog-content.json` → take the branch's
  best-ai-video-generators-pakistan entry, keep everything else.
- Pages after: **120**. Verify: all PASS.

### 10. Guardrails PR — chore/guardrails-clean (merge LAST)
- Push: `git push -u origin chore/guardrails-clean`, open the PR with
  the title/body in PR_DESCRIPTIONS.md, merge.
- Why last: verify_live.py is needed from step 1, but it runs fine from
  the local branch — merging it last keeps audit_seo.py out of every
  earlier conflict. After it merges, the audit contains two equivalent
  content-rules blocks (this PR's function + #58's inline block); a
  follow-up may delete either.
- Pages after: **120**. Verify: all PASS. Then run the rest of
  SEO_POST_DEPLOY_CHECKLIST.md (Search Console + PageSpeed).

## Rollback

If the deployed site breaks after a merge, revert that merge on GitHub
(the PR page has a "Revert" button) or locally:

```
git revert -m 1 <merge-commit-sha>
git push origin main
```

Per PR (use the merge commit created when it merged):
- #57: `git revert -m 1 <merge-sha-of-57>` — restores ratings schema,
  badges and review blocks exactly as they were.
- #53: revert restores the previous homepage template and catalog copy.
- #58: revert restores the hardcoded contract (117-era file); only safe
  before #54/#52 merge — after them, prefer fixing forward.
- #54: revert removes /refund-policy/ (footer links revert with it).
- #52: revert removes the December article.
- #56: revert restores the article's 30-day warranty claims (the
  contradiction returns — revert only together with a catalog decision).
- #41 / #40: revert removes the Descript article / restores the old
  video guide.
- Guardrails: revert removes the script, rules docs and audit check;
  no site content is affected.

After any rollback, re-run verify_live.py and confirm the stage row
matches the new reality before continuing the run.
