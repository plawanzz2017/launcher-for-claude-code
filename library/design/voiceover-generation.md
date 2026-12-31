---
name: voiceover-generation
group: graphic-design-multimedia
description: "Produce narration for videos or ads from a script using recorded or synthetic voice, with pronunciation control, timing to picture and voice-rights checks."
keywords_th: ["ทำเสียงบรรยาย", "เสียงพากย์", "สร้างเสียงอ่านสคริปต์", "พากย์โฆษณา", "เสียงเล่าเรื่องวิดีโอ", "เสียงสังเคราะห์ภาษาไทย", "ทำวอยซ์โอเวอร์"]
keywords_en: ["narration", "voice over", "AI voice", "script read", "pronunciation lexicon", "dubbing", "voice talent", "timing to picture"]
related: ["text-to-speech", "audio-cleanup", "subtitle-generation", "video-editing"]
---
# voiceover-generation

## When to use
- A product explainer or ad needs narration that must fit a fixed running time.
- A Thai script contains numbers, English brand names and abbreviations that need consistent pronunciation.
- A video needs a second-language voice track synced to existing picture.

## When NOT to use
- Cleaning an already recorded voice track: use `audio-cleanup`.
- Only converting text to speech as a technical component or API call: use `text-to-speech`.

## Procedure
1. Confirm the brief: language, tone, target duration, delivery format, and whether the voice is a hired talent or synthetic.
2. Confirm voice rights in writing: talent consent and usage scope, or the synthetic voice license and any platform AI-disclosure rule; never clone a real person's voice without documented permission.
3. Prepare the script for speaking: expand numbers, dates and currency, spell out abbreviations, and build a pronunciation list for names and loanwords; check Thai tone and word-break reads.
4. Estimate timing from a test read: measure seconds per script line, then trim or pace the text to the target length rather than time-stretching heavily.
5. Generate or record in short takes by section so single lines can be redone; keep a consistent distance, mic and settings across takes.
6. Align each take to picture markers; place pauses at scene cuts and keep room tone under gaps.
7. Light cleanup, then loudness measurement to the destination target (confirm LUFS and true peak).

## Output
Mastered narration WAV and delivery file, the final marked-up script with pronunciation notes, a take log, and a rights record naming the voice source and license.

## Verify
- Total duration matches the brief and each line lands on its picture marker.
- Every name, number and loanword in the pronunciation list is read as specified.
- The rights record exists and measured loudness and true peak meet the target.
