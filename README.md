# gdpr-dsar — DSAR processing-as-a-service

EU-facing SMBs that receive a Data Subject Access Request (DSAR) under
GDPR Article 15 have **30 days** to respond with a complete, structured
record of all personal data they hold on the requester.

Most small businesses don't have the legal/eng bandwidth to do this
right. Get it wrong → up to 4% of global revenue in fines.

## What you get

- **One-shot**: $499 per DSAR. Send us the request email + your raw data
  exports (CRM, support tickets, billing). We return a GDPR-compliant
  response packet (PDF + redacted data file + cover letter) within 5
  business days.
- **Subscription**: $499/mo unlimited DSARs. Caps at 10 active requests
  in flight. Priority turnaround. White-label option for agencies.
- **Annual retainer**: $4,999/yr. Same as monthly + a quarterly DSAR
  preparedness review (data-mapping audit, policy template).

## One-liner

Drop a DSAR email and your customer-data dump into a folder. Get back a
defensible, attorney-reviewable response packet in 5 business days for
$499. No subscription. No legal bills.

## Why this is real demand

- ICO (UK) reports 30%+ YoY growth in DSAR volume since 2022
- Subject-rights vendors (OneTrust, TrustArc) start at $25K/yr — out of
  reach for most SMBs
- Your in-house counsel charges $400/hr; a DSAR takes 6-15 hours
- We charge a flat $499 because Claude does the data-categorization and
  draft-response work in minutes

## What we DON'T do

- Tell you whether your data-handling is compliant (that's an audit; out
  of scope)
- Defend you against ICO enforcement (that's a lawyer; we hand you the
  response packet)
- Process Article 17 erasure requests in v1 (those are a separate SKU
  later — they're operationally riskier)

## How it works

1. You buy → you receive an `ock_xxx` API key + a Dropbox-style intake
   folder (a per-customer S3 prefix)
2. You drop into the intake folder:
   - The DSAR email (or a screenshot)
   - Your raw data exports for the named subject (any format we can read:
     CSV, JSON, PDF, screenshots, mailbox dumps)
3. Within 5 business days we return:
   - A GDPR-compliant cover letter (Article 15 response)
   - A structured data file (CSV + JSON) categorized by purpose, source,
     retention period
   - A redacted data file safe to ship to the requester
   - A response-summary PDF for your records

## Pricing

| Tier | Price | What's included |
|---|---|---|
| Single DSAR | $499 one-time | One full response packet |
| Monthly | $499/mo | Up to 10 in-flight DSARs at any time |
| Annual | $4,999/yr | Monthly + quarterly preparedness review |

## Compliance posture

- We process your data in EU-region S3 (eu-west-1) only
- 30-day retention then hard-delete
- DPA available on request (EU SCCs included)
- We are a sub-processor; you remain the data controller

## Order

Buy at https://openclaw-revenue.vercel.app/products/gdpr-dsar
