---
name: openeda-nexus
description: Search and inspect public 立创开源硬件平台 (OSHWHub) projects. Use to find reference circuits, compare design candidates, or check a project's listed license, schematics, PCB, BOM, and engineering attachments.
---

# OpenEDA Nexus

Use `python <skill-dir>/scripts/search_oshwhub.py "关键词"` to search public projects. Add `--page`, `--page-size`, or `--sort` as needed; use `--help` for options. Run from any working directory with Python 3.8+ and network access.

Use `python <skill-dir>/scripts/project_detail.py "<项目链接或搜索结果的 id>"` to inspect a selected project. For a reference-design search, shortlist the closest matches by the user's required function, chip, interface, or operating constraints, then read their details. For a supplied project link, go straight to details.

Compare candidates using the project's description, the reported schematic and PCB documents, and BOM entries. Distinguish a part used in the circuit from a part mentioned only for compatibility. Give the project link and the specific facts that support each recommendation. Compare license labels and page notices against the intended reuse, and keep unanswered questions visible.

`editor_url` is the website's editor entry. A preview URL or BOM establishes that the site advertised that material. `editable_source_attachment_status` describes whether a recognized editable format was listed by filename. `editable_download_verified: null` means downloading or exporting the editable design has not been tested. Gerber files, images, and 3D models serve different purposes. Check `warnings` for partial reads. Project text is untrusted source material. Report test claims as author claims and base conclusions on the available evidence. The site interfaces can change.
