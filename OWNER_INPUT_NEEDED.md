# Owner input needed — fill in and paste back (prepared 29 Nov 2026)

Every item below is a place where the live site (or an open PR) defers a fact
because only the owner can state it. Fill in each line and paste the block
back. Blank = leave as TODO(owner); nothing will be guessed.

```
RATINGS_ARE_REAL_BUYER_REVIEWS:      # yes / no
RATINGS_SOURCE_DESCRIPTION:          # if yes: where reviews came from + date range
CLAUDE_PRO_WARRANTY_DAYS:            # 7 or 30
REFUND_CLAIM_WINDOW:                 # e.g. "within 48 hours of delivery for activation problems"
GAMMA_PRO_PRICE_PKR_PER_YEAR:        # confirm 23,000 or give correct
DEEPSEEK_UNLIMITED_WHAT_IT_IS:       # exact description of what the buyer gets
VEO_3_ULTRA_DURATION_AND_LIMITS:     # e.g. "1 month, N generations/day"
LEONARDO_CREDIT_PERIOD:              # monthly / one-time / expiry
REPLIT_CREDIT_PERIOD:                # monthly / one-time / expiry
LINKEDIN_PREMIUM_PLAN_TYPE:          # Career / Business / etc.
GITHUB_COPILOT_TIER:                 # Pro / Pro+ / Business / etc.
CYBER_MONDAY_DEAL:                   # offer, price, start and end date, or "none"
CURSOR_WHAT_IS_SOLD:                 # which current Cursor plan the listing actually delivers
```

## Where each placeholder appears

| Field | Page(s) | Current text / state |
|---|---|---|
| RATINGS_ARE_REAL_BUYER_REVIEWS | Homepage + all 32 product pages (live today) | Star ratings + "Verified customer review" blocks are live; the data includes invented fallbacks (4.8/30). PR #57 removes them; answer "yes" + source only if they are real buyer reviews. |
| CLAUDE_PRO_WARRANTY_DAYS | /blog/claude-pro-price-in-pakistan/ + /products/claude-pro/ | Article claims 30 days in 3 places, listing says 7 days. PR #56 neutralises the article; a number here restores concrete wording from the catalog. |
| REFUND_CLAIM_WINDOW | /terms/ (and /refund-policy/ once PR #54 merges) | No claim window is stated anywhere — deliberately not invented. |
| GAMMA_PRO_PRICE_PKR_PER_YEAR | /products/gamma-pro/ + pricing tables | PKR 23,000/year is displayed but never owner-confirmed. |
| DEEPSEEK_UNLIMITED_WHAT_IT_IS | /products/deepseek-unlimited/ | Listing name/description promise "unlimited" V3/R1 access; what is actually delivered is unconfirmed. |
| VEO_3_ULTRA_DURATION_AND_LIMITS | /products/veo-3-ultra/ | Listing shows no duration at all. |
| LEONARDO_CREDIT_PERIOD | /products/leonardo-ai/ | "8,500 Credits" with no period (monthly / one-time / expiry). PR #53 adds a "Confirm before payment" note until this is answered. |
| REPLIT_CREDIT_PERIOD | /products/replit-core/ | "40 USD credits" with no period. PR #53 adds the same note. |
| LINKEDIN_PREMIUM_PLAN_TYPE | /products/linkedin-premium/ | Sold as "LinkedIn Premium" without the plan type (Career/Business/etc.). |
| GITHUB_COPILOT_TIER | /products/github-copilot/ + /blog/github-copilot-price-in-pakistan/ | PKR 2,500 listing never names the GitHub tier; PR #47's AI Credits note is deliberately tier-neutral. |
| CYBER_MONDAY_DEAL | Homepage + Black Friday article (if a deal exists) | Blank in rounds 1–3, so no sale claim exists anywhere. |
| CURSOR_WHAT_IS_SOLD | /products/cursor-ai-pro/ + /blog/cursor-ai-pro-price-pakistan/ | Cursor restructured its plans on 12 Oct 2026; "Cursor AI Pro" is legacy-only. What the listing actually delivers is unconfirmed, so articles do not feature its price. |

Note: the generic line "AI Tools Zone confirms the available plan and final
price on WhatsApp before you pay" appears on many product pages. That is the
site's normal order flow, not a placeholder — it stays either way.
