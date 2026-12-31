---
name: 3d-rendering
group: graphic-design-multimedia
description: "Produce 3D renders and turntables: scene scale, PBR materials, lighting, sampling, passes and output format. Pick it for still or animated renders of finished 3D models."
keywords_th: ["เรนเดอร์ 3D", "เรนเดอร์ภาพสินค้า", "ตั้งไฟ 3D", "ใส่วัสดุ PBR", "เรนเดอร์อนิเมชัน", "ลด noise ตอนเรนเดอร์", "เรนเดอร์ภาพสถาปัตย์", "ตั้งกล้อง 3D"]
keywords_en: ["3D render", "PBR materials", "HDRI lighting", "render passes", "denoise", "path tracing", "turntable", "render samples"]
related: ["product-mockup", "architectural-design", "motion-graphics"]
---
# 3d-rendering

## When to use
- A product model needs studio-style stills for a catalogue or ad.
- An architectural or interior scene needs a daylight or night render at a client-specified size.
- A turntable or short animation of a model must be rendered frame by frame.

## When NOT to use
- Fixing or building the geometry itself: use `3d-mesh-repair` or `3d-cad-modeling`.
- Final compositing and cutting of rendered footage: use `video-editing`.

## Procedure
1. Confirm resolution, aspect ratio, frame range, frame rate, deadline, the render engine to use, and the output format.
2. Check model scale and units, applied transforms, normals and missing textures before lighting anything.
3. Assign PBR materials (base color, roughness, metallic, normal) with correct color-space tagging: color maps as sRGB, data maps as non-color.
4. Set the camera focal length and framing, then light with an HDRI plus key, fill and rim lights as needed. Match the reference brief.
5. Run low-sample test renders at reduced resolution. Raise sample count or noise threshold and enable a denoiser, checking that fine detail survives.
6. Estimate the total time: seconds per frame multiplied by frame count, divided by the machines available, and compare to the deadline.
7. Render with useful passes (beauty, depth, ambient occlusion, object ID) in a high-bit-depth format such as EXR, then convert to the delivery format.

## Output
Final still or frame sequence in the specified format and color space, optional render passes, and the scene file with a settings note (engine, samples, resolution).

## Verify
- No fireflies, banding or missing textures at 100% zoom on several frames.
- Scale and proportions match the source model dimensions.
- Frame count, resolution and color space match the brief, and the sequence has no gaps.
