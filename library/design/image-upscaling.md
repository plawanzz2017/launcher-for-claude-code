---
name: image-upscaling
group: graphic-design-multimedia
description: "Enlarge raster images to a target pixel size or print size using resampling or AI super-resolution, with artifact control. Pick when a file is too small for the output."
keywords_th: ["ขยายภาพ", "เพิ่มความละเอียดรูป", "ทำภาพให้คมชัดขึ้น", "รูปแตก", "อัปสเกลภาพ", "ขยายรูปปริ้นท์"]
keywords_en: ["super resolution", "enlarge image", "increase DPI", "resample", "ESRGAN style upscale", "pixelated image", "print resolution"]
related: ["image-restoration", "image-editing", "photo-retouching", "vector-graphics"]
---
# image-upscaling

## When to use
- A small web image must be printed on a banner or A3 poster.
- A screenshot or thumbnail must be enlarged 2x to 4x for a presentation.
- A compressed JPEG needs a larger version without visible blocking.

## When NOT to use
- Logos, icons and line art that can be redrawn: use `vector-graphics`.
- Scratched or faded photos: use `image-restoration` first, then come back here.

## Procedure
1. Compute the target: pixels = print size in inches x required ppi (for example 297 mm = 11.69 in x 300 ppi = 3507 px); confirm the ppi with the printer, since large formats often accept less.
2. Calculate the scale factor from the source pixels and decide whether it is realistic; beyond about 4x any method invents detail.
3. Inspect the source for JPEG blocking, noise and sharpening halos, and clean them before scaling.
4. Choose the method: bicubic or Lanczos for up to roughly 2x; an AI super-resolution model for larger factors on photos. Do one pass at the final factor rather than repeated passes.
5. Check for hallucinated detail: faces, text, patterns and skin texture must not change identity or wording.
6. Apply light output sharpening matched to the viewing distance, and add fine grain if smooth areas look plastic.
7. Export in the required color space and format, and record the method and factor.

## Output
The upscaled image at the stated pixel dimensions and ppi, the untouched source, and a note on method, factor and any areas where detail is synthetic.

## Verify
- Round-trip test: downscale a sharp original by 2x, upscale it back, and compare to the original (SSIM or visual diff) to judge the method.
- Pixel dimensions equal target size x ppi, with the aspect ratio unchanged.
- At 100 percent zoom there are no repeated textures, warped letters or new artifacts around edges.
