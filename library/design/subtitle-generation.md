---
name: subtitle-generation
group: graphic-design-multimedia
description: "Create timed subtitle files (SRT/WebVTT) from audio or a script, with line breaking, reading-speed limits and Thai word segmentation; use for captions or translated subtitles."
keywords_th: ["ทำซับไตเติล", "ใส่ซับภาษาไทย", "ถอดเสียงเป็นซับ", "ไฟล์ srt", "คำบรรยายวิดีโอ", "แปลซับ", "ซับฝัง", "ตัดบรรทัดซับ"]
keywords_en: ["captions", "SRT file", "WebVTT", "closed captions", "transcription timing", "reading speed", "burn-in subtitles", "subtitle translation"]
related: ["speech-to-text", "document-translator", "video-editing", "voiceover-generation"]
---
# subtitle-generation

## When to use
- Turning a recorded talk or video into a timed Thai or English SRT/WebVTT sidecar file for YouTube or a website.
- Translating existing subtitles into another language while keeping cue timing and line limits.
- Burning open captions into a social video where the platform has no caption track.

## When NOT to use
- Only a plain transcript with no timing is needed: use `speech-to-text`.
- Translating a document that has no timeline: use `document-translator`.

## Procedure
1. Confirm the target: platform, language, sidecar or burned-in, and the style spec (confirm the broadcaster or platform limits for characters per line, lines per cue and reading speed).
2. Get the source text: a supplied script, or a transcript with word timestamps; mark speaker changes and non-speech sounds if required.
3. Segment into cues at sentence or clause boundaries; for Thai, which has no spaces between words, break lines only at word boundaries using a Thai word segmenter, never mid-word.
4. Time each cue to the audio. Compute reading speed as characters / (end - start) in seconds and flag cues above the limit; enforce a minimum duration, a maximum duration and a small gap between cues.
5. Write the format correctly: SRT uses `00:00:01,000 --> 00:00:03,500` with numbered cues; WebVTT starts with a `WEBVTT` header and uses a period for milliseconds. Save as UTF-8.
6. Spot-check sync at the start, middle and end of the video to catch drift, especially after frame-rate conversion.
7. For burn-in, check font, outline contrast and placement against the platform UI safe zones.

## Output
One subtitle file per language (SRT or WebVTT, UTF-8), plus a short report of flagged cues (speed, length, overlaps) and the style settings used.

## Verify
- The file parses in a player with no overlapping or zero-length cues and monotonically increasing timestamps.
- Last cue ends no later than the media duration and sync holds at three spot-check points.
- Thai text renders without broken glyphs or tone-mark loss and lines do not split inside a word.
