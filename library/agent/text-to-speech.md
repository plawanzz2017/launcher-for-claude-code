---
name: text-to-speech
group: ai-ml-agent-engineering
description: "Design speech synthesis workflows: text normalization, voice selection, SSML control, loudness targets and intelligibility testing, including Thai. Use when generating spoken audio from text."
keywords_th: ["แปลงข้อความเป็นเสียง", "เสียงพูดสังเคราะห์", "อ่านออกเสียงภาษาไทย", "เลือกเสียงพากย์", "ปรับน้ำเสียง", "ระบบตอบกลับด้วยเสียง"]
keywords_en: ["TTS", "speech synthesis", "SSML", "MOS", "pronunciation lexicon", "LUFS loudness", "voice cloning consent"]
related: ["voiceover-generation", "speech-to-text", "audio-cleanup", "podcast-editing"]
---
# text-to-speech

## When to use
- Adding a spoken Thai voice to an IVR, app or accessibility feature.
- Comparing TTS engines for naturalness, latency and per-character cost.
- Fixing mispronounced numbers, dates, brand names or abbreviations in synthesized audio.

## When NOT to use
- Producing a finished narrated video or ad with mixing: use `voiceover-generation`.
- Transcribing existing speech: use `speech-to-text`.

## Procedure
1. Define use case, language, streaming or offline, latency budget, output format and sample rate, and licence terms for commercial use of each voice.
2. Write a text normalization layer: expand numerals, currency, dates (including Buddhist Era years), phone numbers and abbreviations; handle Thai-English code-switching explicitly.
3. Build a pronunciation lexicon for names and domain terms; apply SSML (breaks, prosody, phoneme tags) only where the chosen engine supports them, which must be confirmed.
4. Assemble a test script of 50-100 sentences covering numbers, long sentences, questions and rare words.
5. Measure intelligibility objectively by running output through ASR and comparing WER to the input text, then run a blind listening test (MOS-style 1-5 scores, several raters).
6. Measure time to first audio and real-time factor under load, plus cost per 1,000 characters.
7. Normalize loudness to the platform target (for example EBU R128 -23 LUFS for broadcast; confirm per channel) and check for clipping and clicks at chunk joins.
8. For any cloned or custom voice, record the speaker's written consent and disclose synthetic audio where required.

## Output
A TTS design and evaluation document: chosen engine and voice, normalization rules, lexicon file, SSML conventions, listening-test and round-trip WER results, latency and cost figures, and consent record.

## Verify
- Round-trip ASR WER on the numeric and date sentences is near the plain-text subset.
- Loudness measured with an LUFS meter meets the stated target.
- Every cloned voice has a stored consent record.
