---
name: motion-graphics
group: graphic-design-multimedia
description: "Plan, build and export animated graphics such as logo stings, lower thirds, kinetic type and social loops to a fixed fps, aspect ratio, codec and safe-area spec."
keywords_th: ["โมชันกราฟิก", "ทำแอนิเมชันโลโก้", "ตัวอักษรเคลื่อนไหว", "โลเวอร์เทิร์ด", "ทำกราฟิกเคลื่อนไหว", "อินโทรวิดีโอ", "ส่งออกไฟล์อนิเมชัน"]
keywords_en: ["animation", "kinetic typography", "logo sting", "lower third", "After Effects", "easing curves", "alpha channel", "looping animation"]
related: ["video-editing", "storyboard-creation", "vector-graphics", "brand-identity"]
---
# motion-graphics

## When to use
- Animating a logo sting or lower third that must follow fixed brand colors, fonts and timing.
- Building animated title cards or kinetic typography for an explainer from an approved storyboard.
- Producing looping 9:16, 1:1 and 16:9 social animations, some needing a transparent (alpha) background for overlay.

## When NOT to use
- Cutting, trimming and assembling live footage on a timeline: use `video-editing`.
- Static artwork or icons with no movement: use `vector-graphics` or `illustration`.

## Procedure
1. Capture the brief: duration, frame rate (23.976/25/29.97/30/60 as the destination requires), resolution, aspect ratios, codec, alpha need, platform.
2. Set the composition to the delivery fps with square pixels; confirm color space (Rec.709 or sRGB) and bit depth before animating.
3. Import brand assets as vectors where possible; record the source, license and font license of every asset.
4. Block key poses and timing first, then apply easing (bezier ease-in/ease-out); avoid linear interpolation except for constant rotation or scrolling.
5. Keep text and logos inside title-safe (commonly 80%) and action-safe (commonly 90%) areas; confirm exact values and platform UI overlays for each aspect ratio.
6. Place markers on audio hits and snap keyframes to whole frames so motion lands on the beat.
7. Render a lossless or high-quality master (for example ProRes 4444 when alpha is needed), then encode delivery files (for example H.264) to the platform bitrate limits.
8. Review at 100% zoom for aliasing, banding in gradients and text shimmer; fix and re-render.

## Output
Master render, one delivery encode per aspect ratio, the project file, a manifest of assets, fonts and licenses, and a spec sheet listing fps, resolution, codec and duration.

## Verify
- ffprobe on each file shows resolution, fps and duration that match the brief.
- Alpha edges composite cleanly over both white and black with no fringing.
- Text and logos stay inside safe areas in every aspect ratio, and every asset has a license entry.
