---
name: background-removal
group: graphic-design-multimedia
description: "Cut a subject out of its background with clean masks, hair and edge refinement, and transparent or solid-color export. Pick for cutouts, e-commerce and compositing."
keywords_th: ["ลบพื้นหลัง", "ตัดภาพ", "แยกวัตถุออกจากพื้นหลัง", "ทำพื้นหลังโปร่งใส", "ตัดผม", "ทำภาพสินค้าพื้นขาว"]
keywords_en: ["cutout", "remove bg", "transparent PNG", "alpha matting", "layer mask", "subject isolation", "white background product"]
related: ["image-editing", "photo-retouching", "product-mockup", "image-restoration"]
---
# background-removal

## When to use
- Product photos need a pure white or transparent background for a marketplace listing.
- A portrait with fine hair must be placed on a new brand-colored background.
- A logo or object from a photo must be reused as a PNG or WebP with alpha.

## When NOT to use
- Fixing damaged or faded photos: use `image-restoration`.
- Placing the cutout into a packaging or device scene: use `product-mockup`.

## Procedure
1. Check the source resolution and focus on the edges; a blurry edge limits mask quality, so note it before starting.
2. Create the first selection with an automatic subject selection or a matting model, then convert it to a layer mask. Never erase pixels.
3. Refine hair, fur and semi-transparent areas (glass, veils) with alpha matting or channel-based masks so the alpha is soft, not binary.
4. Decontaminate edge colors and defringe by about 1 to 2 px to remove old background spill.
5. Keep or rebuild a contact shadow on its own layer when the listing needs grounding.
6. For marketplace white, fill with exactly RGB 255,255,255 and confirm the platform's stated size and margin rules.
7. Export PNG-24 or WebP with alpha, in sRGB, at the original pixel dimensions.

## Output
A layered file with the mask, plus the exported transparent PNG or WebP and, if requested, a solid-background JPEG, with a note on any areas that were hand-painted.

## Verify
- Place the cutout over black, mid-gray and bright magenta; no halo, fringe or leftover background shows.
- The alpha channel has a gradient along edges and hair, not a hard stair-step edge.
- Pixel dimensions and aspect ratio match the source or the specified output size, and the subject is not cropped.
