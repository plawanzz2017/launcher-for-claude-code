---
name: image-editing
group: graphic-design-multimedia
description: "Edit raster images non-destructively: crop, color correction, retouch, compositing, resizing, and export for web or print. Pick it to prepare a finished image from supplied files."
keywords_th: ["แต่งรูป", "ตัดต่อภาพ", "แก้สีภาพ", "ปรับขนาดรูป", "ลบวัตถุในภาพ", "เตรียมไฟล์ภาพพิมพ์", "ส่งออกรูปสำหรับเว็บ", "รีทัชภาพ"]
keywords_en: ["photo editing", "color correction", "non-destructive layers", "crop and resize", "export for web", "300 dpi print", "compositing", "sRGB CMYK"]
related: ["photo-retouching", "background-removal", "image-restoration", "image-upscaling"]
---
# image-editing

## When to use
- Preparing a product, social or banner image from supplied photos to an exact size and format.
- Correcting exposure, white balance or color cast across a set of images.
- Compositing elements or removing blemishes and distractions from a single image.

## When NOT to use
- Replacing or cutting out a background as the main job: use `background-removal`.
- Enlarging low-resolution images with detail synthesis: use `image-upscaling`.

## Procedure
1. Confirm the brief: target channel, pixel dimensions or print size, aspect ratio, file format, color profile, file size limit and brand rules. Check that usage rights exist for every source asset.
2. Keep the original untouched; work on a copy using layers, adjustment layers and masks so edits stay reversible.
3. Crop and straighten first to the target aspect ratio, leaving safe margins for platform overlays.
4. Correct tone and color: exposure, white balance using a neutral reference, then contrast and saturation; compare against the brand color values where given.
5. Retouch: spot-heal, clone, frequency separation for skin only if requested, and avoid altering subject identity or product features beyond the brief.
6. Resize with the right resampling (downscale with bicubic or Lanczos, then light sharpening); for print compute pixels = inches x dpi (for example 300 dpi).
7. Convert to the delivery profile (sRGB for web; the printer's CMYK profile for print, confirmed with the printer) and export with suitable compression and metadata handling.
8. Save the layered master and a short change note.

## Output
Exported image files in the requested sizes and formats, plus the layered master file and a brief edit log.

## Verify
- Pixel dimensions, aspect ratio and file size match the brief.
- Colors look correct in the target profile and skin or brand colors are not shifted.
- No visible halos, clone repeats, banding or compression artifacts at 100 percent.
