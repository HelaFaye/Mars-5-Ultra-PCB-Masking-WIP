# Preserved prior-art source snapshots

This directory archives immutable, curated upstream source snapshots for this project. Files in each `snapshot/` tree are verbatim copies of files from the upstream Git commits below. Their content-addressed Git blob IDs were checked against the original repositories' Git trees; see [ARCHIVE_INDEX.md](ARCHIVE_INDEX.md).

| Project | Upstream commit | License | Snapshot |
|---|---|---|---|
| Photonic Etcher | [7e304390eb01825aa3515fc29dbf1e6228529e01](https://github.com/Andrew-Dickinson/photonic-etcher/commit/7e304390eb01825aa3515fc29dbf1e6228529e01) (2024-03-19) | MIT; Andrew Dickinson, 2022; preserved in snapshot/LICENSE.txt | 32 files |
| QwicktracePCB / QwickFab | [da129493096f6861ddb37b46a00a008400afb3a4](https://github.com/joelkoz/QwicktracePCB/commit/da129493096f6861ddb37b46a00a008400afb3a4) (2025-04-12) | MIT; Joel Kozikowski, 2021; preserved in snapshot/LICENSE | 74 files |

## What is preserved

- **Photonic Etcher:** its application source, Gerber/stackup processing, layer-mask operations, UI, package manifest and lockfile, and release/build workflows.
- **QwicktracePCB:** the full exposure/alignment-relevant source modules, supporting UI and coordinate utilities, the relevant process documentation, all board/process profiles, and the original exposure-table design data (11 Gerber/drill/job files, KiCad sources, and 9 STL exports).

## Reuse guidance

- Photonic Etcher is a strong candidate for reuse of Gerber intake, stackup/layer rendering, previews, drill subtraction, inversion, per-side mirroring, and anchor/offset placement. Its `build-photon-file.ts` and `render-to-photon.ts` implement Anycubic Photon serialization. **Do not use those serializers to write Mars 5 Ultra GOO.**
- Qwicktrace is a strong reference for board bounding boxes, coordinate transforms, project/profile structures, fiducial alignment, deskew, exposure canvas, and manual two-sided operator workflow. Its broader app includes CNC, GPIO, laser, and machine-control functionality; archived controller code is **reference-only** and has not been integrated or executed.
- The Qwicktrace STL files are exposure-table design exports from a different hardware setup. They are reference geometry only—not Mars 5 Ultra fit parts.
- Preserve the MIT notices and attribution when adapting any source. Review dependency licenses separately before importing dependencies. UVtools remains an external CLI boundary in this project; an in-process UVtools.Core integration requires separate AGPL-3.0 compliance review.
- No upstream binary writer, CNC control, printer API, actuator code, or measured mechanical dimension is accepted as compatible merely because it is archived.

## Deliberately omitted upstream assets

- Photonic Etcher: demo animation, logos/icons, and generated public-site raster assets.
- Qwicktrace: unrelated CNC and etch-tank mechanical assets, controller board manuals, Numbers spreadsheets, screenshots/splash art, and the prebuilt `pcb2gcode.zip` binary.
- Omissions are deliberate scope choices, not claims that the upstream files do not exist. Exact source commits remain linked above.

## Counts

- 32 Photonic Etcher files.
- 74 QwicktracePCB files.
- 106 total mirrored files. Each row in ARCHIVE_INDEX.md records original path, size, copied blob SHA-1, and the original upstream blob SHA-1.
