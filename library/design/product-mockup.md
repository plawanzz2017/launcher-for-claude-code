---
name: product-mockup
group: graphic-design-multimedia
description: "Place artwork onto product, packaging or device mockups with correct scale, perspective, lighting and export. Pick for presentation visuals of unmade products."
keywords_th: ["มockup สินค้า", "ม็อคอัพบรรจุภัณฑ์", "จำลองงานบนสินค้า", "ม็อคอัพกล่อง", "ใส่ลายบนเสื้อ", "ภาพพรีเซนต์งาน", "ไดไลน์"]
keywords_en: ["packaging mockup", "smart object", "dieline", "perspective warp", "apparel mockup", "label placement", "presentation render"]
related: ["3d-rendering", "brand-identity", "image-editing"]
---
# product-mockup

## When to use
- A client needs to see a label or box design on a realistic bottle, bag or carton before printing.
- A T-shirt, mug or tote design must be shown on several product colors.
- An app or website must be presented on a phone or laptop screen image.

## When NOT to use
- Fully modeled, lit 3D scenes: use `3d-rendering`.
- Cutting the product out of a photo first: use `background-removal`.

## Procedure
1. Gather the product's real dimensions, the dieline from the packaging supplier, the artwork files and the intended display channel.
2. Pick or build a mockup template and confirm its license allows commercial and client use.
3. Scale the artwork to true size: for a 100 mm label, the pixel width must equal 100 mm at the template's pixels per mm, not just look right.
4. Insert the artwork into the template's smart object or layer; use warp or displacement for curved surfaces so edges follow the form.
5. Match lighting: apply highlights and shadows as multiply and screen layers over the artwork, and keep the base shading visible.
6. Soft-proof from CMYK to sRGB so on-screen colors are close to the print, and state that the mockup is not a color proof.
7. Add a neutral or brand background, and export at the required size in sRGB.

## Output
Presentation images (PNG or JPEG) of each variant, the layered mockup file, and a note listing the template source, license and the dieline used.

## Verify
- Artwork dimensions on the product match the dieline measurements.
- Text and logo remain readable and unwarped after perspective, and seams or folds do not cut key elements.
- Shadows and highlights are consistent with one light direction across all variants.
