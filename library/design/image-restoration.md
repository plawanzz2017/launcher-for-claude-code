---
name: image-restoration
group: graphic-design-multimedia
description: "Restore damaged or aged photos and scans: remove dust, scratches, fading, noise and color cast non-destructively. Pick for old prints, not for new composites."
keywords_th: ["ซ่อมรูปเก่า", "ลบรอยขีดข่วนรูปถ่าย", "แก้ภาพซีด", "ฟื้นฟูภาพถ่าย", "ซ่อมรูปขาด", "ปรับสีรูปเก่า"]
keywords_en: ["old photo repair", "scratch removal", "fade correction", "dust and scratches", "scan cleanup", "color cast fix", "damaged photo"]
related: ["photo-retouching", "image-editing", "image-upscaling", "background-removal"]
---
# image-restoration

## When to use
- A family or archive print has creases, tears, stains or yellowing and needs a clean digital copy.
- A faded color slide or negative scan has a strong color cast and lost contrast.
- A noisy or dusty scan must be cleaned before reprint or publication.

## When NOT to use
- Cosmetic edits on a new photo (skin, blemishes): use `photo-retouching`.
- Enlarging a low-resolution image without damage: use `image-upscaling`.

## Procedure
1. Confirm the source and rights: who owns the photo, and is permission to alter and publish recorded.
2. Re-scan if possible at 600 dpi or higher, 16-bit TIFF, no auto-enhance; keep the untouched original read-only.
3. Work on duplicate layers: crop and deskew first, then remove dust and scratches with healing or clone layers, never on the base.
4. Denoise luminance and chroma separately; stop before skin and paper grain turn waxy.
5. Fix color cast with Curves or Levels using a neutral gray or white point sampled from the image; check the RGB values of that sample after the correction.
6. Recover contrast by adjusting black and white points without clipping; watch the histogram.
7. Sharpen last, with unsharp mask at a small radius, viewed at 100 percent.
8. Do not let generative fill invent faces or text; mark any reconstructed area in the notes.

## Output
A layered master (PSD or layered TIFF), a flattened sRGB JPEG or TIFF for delivery, and a short change log listing the repairs, the reconstructed areas and the rights status.

## Verify
- Compare before and after at 100 percent zoom in the same five regions; no halos, smeared texture or repeated clone patterns.
- The histogram shows no clipped shadows or highlights and neutral areas read near equal R, G, B.
- The original file is unchanged (checksum matches) and every repair sits on a separate layer.
