---
name: media-asset-management
group: graphic-design-multimedia
description: "Organize images, video and audio libraries with naming rules, metadata, checksums, proxies and a license register; use to catalog, deduplicate and hand off creative assets."
keywords_th: ["จัดระเบียบไฟล์มีเดีย", "ตั้งชื่อไฟล์รูปวิดีโอ", "ทำคลังสื่อ", "หาไฟล์ซ้ำ", "ทะเบียนลิขสิทธิ์ภาพ", "เมทาดาตาไฟล์", "ส่งมอบไฟล์งานออกแบบ"]
keywords_en: ["DAM", "digital asset management", "file naming convention", "duplicate detection", "XMP metadata", "checksum", "license register", "proxy files"]
related: ["document-indexing", "knowledge-base-builder", "backup-strategy", "template-manager"]
---
# media-asset-management

## When to use
- A shared drive holds thousands of unnamed photos, clips and audio files from several projects and nobody can find the approved versions.
- A project is being handed to a client or archive and needs a verified, documented asset package.
- A team needs a license register showing which stock or music assets are cleared, for which use and until when.

## When NOT to use
- Indexing text documents or PDFs for search: use `document-indexing`.
- Designing the backup and restore strategy itself: use `backup-strategy`.

## Procedure
1. Define scope and inventory: scan the source folders read-only and export a list of path, size, modified date, type and dimensions or duration.
2. Compute a SHA-256 checksum for every file to find exact duplicates; treat visually similar near-duplicates as separate and flag them for human review.
3. Agree a naming convention such as project_asset_version_date with zero-padded version numbers and no spaces or special characters; confirm it with the team.
4. Design a folder taxonomy separating raw, working, approved and delivered files, with a defined place for proxies.
5. Write metadata (title, creator, keywords, copyright, usage terms) in XMP or IPTC fields, or in a sidecar catalog when embedding is not possible.
6. Build the license register: source, license type, permitted use, territory, expiry, proof link; mark assets with no proof as not cleared.
7. Produce a move or rename plan as a dry run mapping old path to new path; do not move or delete anything until the plan is approved, and propose duplicate removals only as a list for the owner.

## Output
Catalog spreadsheet or CSV with checksums and metadata, naming and folder spec, license register, duplicate report, and an approved old-to-new path mapping.

## Verify
- Row count in the catalog equals the file count on disk, and every checksum is unique except listed duplicates.
- After applying the mapping, each new path resolves and the checksum matches the original.
- Every asset in a delivered package has a license entry or an explicit not-cleared flag.
