---
name: audio-cleanup
group: graphic-design-multimedia
description: "Remove noise, hum, clicks and sibilance from speech recordings and normalize loudness to a target LUFS and true peak; use for rough recordings before publishing."
keywords_th: ["ลบเสียงรบกวน", "ตัดนอยส์", "ปรับเสียงพูดให้ชัด", "ลบเสียงฮัม", "ปรับความดังเสียง", "แก้เสียงอัดไม่ชัด", "เสียงก้อง", "ทำเสียงให้สะอาด"]
keywords_en: ["noise reduction", "denoise", "de-ess", "loudness normalization", "LUFS", "remove hum", "dereverb", "spectral repair"]
related: ["podcast-editing", "voiceover-generation", "video-editing", "speech-to-text"]
---
# audio-cleanup

## When to use
- A phone or laptop interview has constant fan or air-conditioner noise under the voice.
- A recording has 50/60 Hz mains hum, mouth clicks, plosives or harsh sibilance.
- Several clips from different sources need one consistent loudness before delivery.

## When NOT to use
- Arranging episodes, cutting fillers and adding intros: use `podcast-editing`.
- Creating new speech from text: use `voiceover-generation`.

## Procedure
1. Copy the originals to a read-only folder and work on duplicates; log the sample rate, bit depth, channel layout and format.
2. Listen on headphones and view the spectrogram to classify the problems: broadband noise, tonal hum, clicks, reverb, clipping.
3. Repair clipping and clicks first, then remove hum with narrow notch filters at the mains frequency and its harmonics.
4. Apply a high-pass filter around 80 Hz for speech and broadband noise reduction from a noise-only sample; keep reduction modest to avoid watery artifacts.
5. De-ess and apply gentle compression; then EQ for clarity, checking the result by A/B at matched volume.
6. Normalize loudness by measurement, not by ear: for example ffmpeg loudnorm in two passes, to the destination target (EBU R128 broadcast is -23 LUFS; confirm the platform's integrated LUFS and true-peak ceiling).
7. Export at the delivery sample rate and codec, keeping a lossless master.

## Output
Cleaned master (WAV) and delivery file, a processing log listing each step and setting, and a before/after measurement table of integrated LUFS, loudness range and true peak.

## Verify
- Measured integrated loudness and true peak meet the stated target within tolerance.
- A/B at matched level shows no pumping, watery artifacts or lost consonants.
- Left and right channels are in phase and the noise floor in silent sections is lower than in the original.
