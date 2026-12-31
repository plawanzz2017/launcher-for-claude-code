---
name: vector-graphics
group: graphic-design-multimedia
description: "Build clean, scalable vector artwork (SVG, AI, EPS, PDF) with correct paths, color mode and export. Pick it for logos, icons and shapes that must scale, not for painterly or photo work."
keywords_th: ["เวกเตอร์", "ไอคอน", "ไฟล์ SVG", "วาดด้วย pen tool", "แปลงภาพเป็นเวกเตอร์", "ไฟล์ AI", "ออกแบบโลโก้เวกเตอร์", "ปรับเส้นพาธ"]
keywords_en: ["SVG", "bezier path", "icon set", "vectorize", "outline stroke", "artboard", "Illustrator", "pathfinder"]
related: ["logo-design", "illustration", "brand-identity", "poster-design"]
---
# vector-graphics

## When to use
- A logo or icon set must scale from favicon to billboard.
- A raster sketch or low-resolution logo has to be redrawn as clean paths.
- Artwork is going to a cutter, embroidery or print vendor that requires vector files.

## When NOT to use
- Brand-mark concept exploration and naming rules: use `logo-design`.
- Painterly, textured or character scenes: use `illustration`.

## Procedure
1. Confirm the target use, required formats (SVG, PDF, EPS, AI), color mode (RGB for screen; CMYK or named spot colors for print) and brand colors from the guideline.
2. Set the artboard to the final size. For icons, define a grid and a consistent stroke weight.
3. Trace or redraw with the fewest anchor points that hold the curve, with smooth handles and no stray points, open paths or overlapping duplicates.
4. Build shapes with boolean operations. Keep strokes live while designing, then outline strokes and convert text to outlines for handoff, keeping an editable copy.
5. Name layers and groups, and use shared swatches so a color change is one edit.
6. For SVG, set a viewBox, remove hidden or unused elements and metadata, and avoid embedded raster images unless required.
7. Export each format, plus a PNG preview, and open each file in a different viewer.

## Output
The source vector file, the exported SVG, PDF or EPS files, a PNG preview, and a list of colors and fonts used with their licences.

## Verify
- Zoom to 800% or more: edges are crisp, with no gaps or misaligned joins.
- Opened in another application, fonts, colors and strokes render the same as in the source.
- The file contains no embedded raster or clipped hidden content unless intended.
