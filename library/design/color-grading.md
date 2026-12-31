---
name: color-grading
group: graphic-design-multimedia
description: "Color grade video or stills using scopes, shot matching and a defined output color space. Pick it when a project needs a consistent look or deliverable-safe levels, not for single-photo spot fixes."
keywords_th: ["เกรดสี", "ปรับสีวิดีโอ", "ทำ LUT", "ปรับโทนสี", "แมตช์สีระหว่างช็อต", "ปรับสีหนัง", "โทนสีภาพยนตร์", "แก้สีผิดเพี้ยน"]
keywords_en: ["color grade", "LUT", "log footage", "vectorscope", "waveform", "shot matching", "color correction", "Rec.709"]
related: ["video-editing", "photo-retouching", "image-editing", "motion-graphics"]
---
# color-grading

## When to use
- Footage from two cameras or different days must look like one scene.
- Log or RAW footage needs a transform to the delivery color space.
- A brand wants a repeatable look applied across a photo set or campaign videos.

## When NOT to use
- Removing blemishes or objects in a single photo: use `photo-retouching`.
- Cutting, pacing or audio work on the timeline: use `video-editing`.

## Procedure
1. Confirm the delivery spec: color space and gamma (for example Rec.709 with the gamma the broadcaster or platform requires), HDR or SDR, and legal-range limits. Confirm the camera's source color space.
2. Set the project color management so input transform, working space and output transform are explicit. Avoid stacking a creative LUT on top of unconverted log.
3. Correct first: exposure, white balance and contrast, read on the waveform, histogram and RGB parade rather than by eye alone.
4. Match shots to a hero shot using the parade and the vectorscope. Keep skin tones near the skin-tone line.
5. Add the creative look as a separate node or layer, so it can be turned off. Use secondary qualifiers or power windows only where needed.
6. Check levels against the legal range and clipped highlights or crushed blacks, and compare against the reference frame on a calibrated display.
7. Export the deliverables and, if requested, a LUT, noting its input and output spaces.

## Output
Graded masters or stills in the specified format, the LUT or grade file if requested, and a note of the color pipeline used.

## Verify
- Scopes show no clipping beyond the delivery limits and consistent skin tone across shots.
- Switching the creative-look node off returns a neutral, correct image.
- The export plays with the same look in a second player, with no gamma shift.
