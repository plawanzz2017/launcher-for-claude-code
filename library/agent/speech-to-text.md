---
name: speech-to-text
group: ai-ml-agent-engineering
description: "Design and evaluate speech recognition pipelines including audio prep, VAD, diarization and WER/CER scoring, with Thai-specific text normalization. Use for transcription workflows."
keywords_th: ["ถอดเสียงเป็นข้อความ", "แปลงเสียงเป็นตัวอักษร", "ถอดเทป", "รู้จำเสียงพูด", "ถอดความการประชุม", "ภาษาไทย"]
keywords_en: ["ASR", "transcription", "word error rate", "diarization", "voice activity detection", "Whisper alternative", "real-time factor"]
related: ["subtitle-generation", "audio-cleanup", "text-to-speech", "meeting-minutes"]
---
# speech-to-text

## When to use
- Transcribing Thai or mixed Thai-English call recordings or meetings.
- Comparing ASR engines on your own audio before choosing one.
- Building batch or streaming transcription with speaker labels and timestamps.

## When NOT to use
- Turning a transcript into minutes and action items: use `meeting-minutes`.
- Generating timed caption files from finished text: use `subtitle-generation`.

## Procedure
1. Capture requirements: language and dialect, domain vocabulary, batch or streaming, latency budget, speaker count, privacy limits on sending audio off-site.
2. Inspect audio: sample rate, channels, codec, clipping, noise. Resample to the engine's expected rate (commonly 16 kHz mono; confirm) with ffmpeg.
3. Add voice activity detection to cut silence and chunk long files with overlap so words are not split at boundaries.
4. Build a test set of at least a few hours of real audio with human reference transcripts, stratified by noise, accent and channel.
5. Normalize reference and hypothesis identically (numerals, punctuation, casing, Thai digits). Thai has no spaces, so segment words with a fixed tokenizer or report CER alongside WER.
6. Score WER = (S + D + I) / N; report substitution, deletion and insertion separately, plus real-time factor and cost per audio hour. Track error on named entities and domain terms.
7. Add custom vocabulary or post-correction only if it lowers WER on held-out audio; add diarization and check DER if speakers matter.
8. Log engine version and settings per transcript so results are traceable.

## Output
A pipeline spec and evaluation report: preprocessing settings, engine comparison table (WER, CER, RTF, cost), error breakdown by condition, and a transcript format with timestamps and confidence.

## Verify
- Reference and hypothesis pass through the same normalizer, shown by one worked example.
- WER is computed on audio the engine was not tuned on.
- Spot-check 10 low-confidence segments against the audio.
