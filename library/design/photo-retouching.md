---
name: photo-retouching
group: graphic-design-multimedia
description: "Non-destructive photo retouching: skin, blemish, dodge and burn, cleanup, and export for web or print. Pick it for fixing a specific photo, not for broad edits or grading."
keywords_th: ["แต่งรูป", "รีทัชภาพ", "ลบสิว", "ลบริ้วรอย", "ปรับผิวเนียน", "ลบวัตถุในภาพ", "แต่งรูปสินค้า", "เกลี่ยแสงเงา"]
keywords_en: ["retouch", "frequency separation", "dodge and burn", "blemish removal", "skin smoothing", "clone stamp", "healing brush", "beauty retouch"]
related: ["image-editing", "background-removal", "color-grading", "image-restoration"]
---
# photo-retouching

## When to use
- A portrait or product photo needs blemish, dust or stray-object cleanup before publishing.
- A client wants skin evened out while keeping pore texture.
- A batch of campaign photos needs a consistent retouch and delivery in several sizes.

## When NOT to use
- Whole-image tone or look changes across many shots: use `color-grading`.
- Cutting a subject out of its backdrop: use `background-removal`.

## Procedure
1. Confirm the brief: channel, final pixel size, color space (sRGB for web; the printer's profile for print), and who owns the image and any model release.
2. Duplicate the original and work in 16-bit with layers only: healing layers, curves, masks, smart objects. Never paint on the background layer.
3. Remove temporary flaws first (spots, dust, stray hairs) with healing or clone on an empty layer, sampling nearby areas of matching texture.
4. For skin, split into low and high frequency layers. Smooth tone on the low layer with a Gaussian blur and keep texture on the high layer. Check at 100% zoom that pores remain.
5. Shape light with dodge and burn on curves layers set to soft light or a pair of curves, with a low flow.
6. Apply only the agreed alterations to faces and bodies. Do not alter news, ID or before/after photos in ways that mislead.
7. Sharpen once, for the output size, then export the sRGB JPEG or PNG at the target size, plus a layered master.

## Output
A layered master file (PSD or TIFF), the delivery exports at the specified sizes and profile, and a short change log listing each edit type.

## Verify
- Zoom to 100% and look for repeating clone patterns, halos around edits, or plastic skin.
- Toggle the original against the result to confirm no unrequested change to shape, eyes, text or logos.
- Confirm the exported dimensions, embedded profile and file size match the brief.
