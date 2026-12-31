---
name: video-editing
group: graphic-design-multimedia
description: "Edit footage into a finished video: timeline setup, cuts, audio levels, titles, aspect ratios and export. Pick it for assembling and delivering video, not for generating clips or grading alone."
keywords_th: ["ตัดต่อวิดีโอ", "ตัดต่อคลิป", "ใส่ซับไตเติ้ล", "ปรับเสียงวิดีโอ", "ตัดต่อ YouTube", "ตัดต่อ Reels TikTok", "เอ็กซ์พอร์ตวิดีโอ", "ใส่ไตเติ้ล"]
keywords_en: ["video edit", "timeline", "rough cut", "loudness LUFS", "export H.264", "aspect ratio 9:16", "b-roll", "proxy workflow"]
related: ["color-grading", "subtitle-generation", "motion-graphics", "audio-cleanup"]
---
# video-editing

## When to use
- Raw interview or event footage must be cut into a timed, branded video.
- One master video needs 16:9, 1:1 and 9:16 versions for different channels.
- A video needs titles, music, subtitles and a loudness-compliant mix before upload.

## When NOT to use
- Creating clips from a text prompt or image: use `video-generation`.
- Detailed look development or shot matching: use `color-grading`.

## Procedure
1. Confirm runtime, platforms, resolution, frame rate, aspect ratios, and the brand's fonts, logos and music licences.
2. Create the sequence at the source frame rate and the delivery resolution. Do not mix frame rates without a deliberate conform.
3. Organize bins, label takes and, for heavy footage, generate proxies for editing, switching back to originals for export.
4. Make a rough cut for story, then a fine cut for pacing, with J-cuts and L-cuts and b-roll over jump cuts.
5. Mix audio: dialogue first, then music ducked under it and effects. Target the loudness the platform specifies (confirm the figure for each, such as a LUFS target) and keep true peak below the limit.
6. Add titles inside title-safe areas and subtitles, then check readability on a phone-size preview.
7. Export with the platform's codec, bitrate and container, and reframe each aspect ratio manually rather than by stretching.

## Output
The exported video files per platform, the project file, the subtitle file (SRT or similar), and a short list of music and footage credits.

## Verify
- Play the full export: no dropped frames, black flashes, or audio/video sync drift at the end.
- Loudness and peak readings match the platform target.
- Frame rate, resolution and aspect ratio of each file match the brief, and captions match the speech.
