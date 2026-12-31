---
name: podcast-editing
group: graphic-design-multimedia
description: "Edit podcast episodes from raw multitrack recordings: remove fillers and dead air, level speakers, add intro/outro, hit loudness targets and export with metadata and chapters."
keywords_th: ["ตัดต่อพอดแคสต์", "ตัดคำฟุ่มเฟือย", "ปรับเสียงผู้พูดหลายคน", "ใส่เพลงอินโทร", "ส่งออกพอดแคสต์", "ตัดช่วงเงียบ", "ใส่ชื่อตอนและแชปเตอร์"]
keywords_en: ["podcast production", "multitrack editing", "filler word removal", "loudness -16 LUFS", "ID3 tags", "chapter markers", "RSS cover art", "double-ender"]
related: ["audio-cleanup", "speech-to-text", "subtitle-generation", "media-asset-management"]
---
# podcast-editing

## When to use
- A two-host recording with separate tracks needs filler words, long pauses and crosstalk edited out.
- An episode needs an intro, outro and sponsor spot inserted with correct music levels.
- A finished episode must be exported with tags, chapters and cover art for a podcast host.

## When NOT to use
- Only repairing noise or hum on a single recording: use `audio-cleanup`.
- Producing a transcript or captions from the audio: use `speech-to-text` or `subtitle-generation`.

## Procedure
1. Collect raw tracks, ensure the same sample rate, and sync double-ender or remote tracks using a clap or waveform alignment; confirm there is no drift across the full length.
2. Rough-cut: remove false starts, long silences and off-topic sections; keep natural breaths and shorten rather than delete every pause.
3. Remove fillers selectively and check each cut at zero crossings with short crossfades to avoid clicks.
4. Per-speaker processing: high-pass, noise reduction if needed, light compression and EQ; level speakers against each other first.
5. Mix music and sponsor beds under or between speech with ducking; confirm music and sound-effect licenses.
6. Measure the final mix and normalize to the host's target (commonly around -16 LUFS integrated for stereo; confirm the platform value and true-peak ceiling).
7. Export (for example MP3 or AAC at the host's bitrate) and write ID3 tags, episode title, chapters and artwork; confirm the artwork size and format the directory requires.

## Output
Final episode audio file, lossless master, chapter list with timestamps, tagged metadata and cover art, plus an edit log noting removed sections longer than a few seconds.

## Verify
- Measured loudness and true peak meet the stated targets, and speakers sit at similar levels.
- Listening at every cut point reveals no clicks, clipped words or lost meaning.
- Tags, chapter timestamps and artwork display correctly when the file is opened in a player.
