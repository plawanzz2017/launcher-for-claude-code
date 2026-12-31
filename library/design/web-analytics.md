---
name: web-analytics
group: web-development-ui-ux
description: "Plan and implement website tracking: event taxonomy, GA4/GTM tags, consent, funnels and KPI reports. Pick it when you need trustworthy visitor and behavior metrics for a site."
keywords_th: ["วิเคราะห์เว็บไซต์", "ติดตั้ง Google Analytics", "ตั้งค่า event tracking", "วัดผลผู้เข้าชม", "ดู funnel การสมัคร", "Google Tag Manager", "ความยินยอมคุกกี้", "รายงาน traffic"]
keywords_en: ["GA4", "Google Tag Manager", "dataLayer", "event taxonomy", "UTM parameters", "consent mode", "bounce rate", "funnel report"]
related: ["conversion-analysis", "conversion-optimization", "seo-optimization", "marketing-dashboard"]
---
# web-analytics

## When to use
- Setting up tracking on a new site and defining which events and conversions to measure.
- Numbers disagree between analytics, the backend and the ad platform and someone must find out why.
- Building a traffic and funnel report for a stakeholder.

## When NOT to use
- Deciding what to change to lift sign-ups after the data exists: use `conversion-optimization`.
- Building a polished marketing dashboard: use `marketing-dashboard`.

## Procedure
1. Write the measurement plan: business questions, one KPI each, owner, and the decision it will inform. Drop metrics nobody will act on.
2. Define an event taxonomy with consistent snake_case names, required parameters and a data dictionary; map recommended GA4 events before inventing custom ones. Confirm current platform limits on event and parameter counts.
3. Implement through a dataLayer pushed by the app and read by Google Tag Manager or the chosen tag system; avoid hard-coded duplicate tags.
4. Handle privacy: collect consent before non-essential tags fire (consent mode or equivalent), avoid sending personal data such as emails or names in parameters, and check PDPA or GDPR obligations with the data owner.
5. Standardize campaign tagging with UTM source, medium and campaign values in a shared naming sheet.
6. Exclude internal traffic and bots, and set the conversion definitions and attribution window explicitly.
7. Build funnel steps with drop-off per step, and reconcile one conversion against the backend order or sign-up count.
8. Document sampling, thresholds and known blind spots such as ad blockers.

## Output
- Measurement plan and event dictionary.
- Tag configuration notes or dataLayer code.
- Report definitions: metric formulas, segments, date ranges.

## Verify
- Use the tag debug or preview mode to confirm each event fires once with correct parameters.
- Backend conversions match analytics within a stated tolerance over the same period and timezone.
- No event with personal data appears in the raw reports; nothing fires before consent is given.
