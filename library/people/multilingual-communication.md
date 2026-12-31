---
name: multilingual-communication
group: communication-collaboration
description: "Write or adapt a message across Thai, English and other languages, preserving meaning, register, names and terms. Pick it when one message must reach audiences in different languages."
keywords_th: ["สื่อสารหลายภาษา", "แปลอีเมลไทยอังกฤษ", "เขียนสองภาษา", "ปรับภาษาให้เหมาะกับผู้รับ", "ข้อความไทย-อังกฤษ", "ตรวจคำแปลศัพท์เฉพาะ"]
keywords_en: ["bilingual message", "localization", "Thai English translation", "register", "glossary", "cross-cultural communication"]
related: ["document-translator", "tone-adjustment", "professional-email", "presentation-translator"]
---
# multilingual-communication

## When to use
- An announcement or email must go out in both Thai and English to a mixed team.
- A message to a foreign partner must keep Thai business courtesy yet read naturally in English.
- A glossary of product or legal terms must stay consistent across languages.

## When NOT to use
- Translating whole files or documents: use `document-translator`.
- Only changing the tone in one language: use `tone-adjustment`.

## Procedure
1. Identify each audience, its language, formality level and cultural expectations (Thai honorifics and polite particles, English directness).
2. Write the source message first with a clear core: purpose, facts, action, deadline. Remove idioms that do not translate.
3. Build or reuse a glossary for product names, legal terms, job titles and abbreviations; confirm approved translations with the owner.
4. Adapt rather than translate word for word: change structure, politeness and examples for each language while keeping facts identical.
5. Keep proper nouns, numbers, units, currency and dates unambiguous: use ISO 8601 dates (YYYY-MM-DD), state Buddhist Era versus Gregorian year explicitly, and give the time zone.
6. Back-check: compare each version against the source for omissions, added meaning and false friends; flag doubtful phrases for a native reviewer.
7. Check formatting and encoding (UTF-8, Thai line breaks, fonts) in the target channel.

## Output
One message in each requested language, a short glossary table of terms used, and a list of items flagged for native-speaker review.

## Verify
- Dates, numbers, names and deadlines are identical across versions, with year era stated.
- Glossary terms are used consistently in every version.
- The Thai and English versions carry no extra or missing commitments.
