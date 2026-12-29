<div align="center">

# CAD Engineering Skill

Open-source mechanical CAD, zero-support FDM DfAM, snap-fit engineering, B-Rep verification, and offline Three.js inspection for AI coding agents.

[Feature Showcase](#feature-showcase) · [Engineering Principles](#engineering-principles) · [Repository Layout](#repository-layout) · [Quickstart](#quickstart) · [MIT License](LICENSE)

<br />

![Offline Three.js CAD Inspector — Snap-Fit Electronics Enclosure](docs/images/01_full_studio_dark.png)

<sub>Parametric Snap-Fit Electronics Enclosure rendered in the offline MIT Three.js CAD Inspector — zero CDN calls, ~48 ms startup.</sub>

</div>

---

## Overview

A vendor-neutral `SKILL.md` package built for **Google Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the open skill convention. It gives coding agents textbook mechanical design rules, automated watertight and B-Rep verification gates, and a self-contained 3D CAD studio that runs offline in any browser or sandboxed preview.

---

## Feature Showcase

The included example ([`build_enclosure.py`](examples/snap_fit_enclosure/build_enclosure.py)) generates a watertight 3-part **Snap-Fit Electronics Enclosure** in pure Python 3.12 stdlib with zero external dependencies (0 open edges, 0 non-manifold edges, 0.00 mm overlap):

- **Base Housing** (`enclosure_base.stl`) — 2.10 mm walls (5 × 0.42 mm nozzle lines), 0.40 mm elephant's-foot chamfer, elongated M4 mounting ears, four hollow M3 standoffs on a 58 × 40 mm pitch, and an internal 45° support-free snap catch groove.
- **Controller PCB** (`pcb_controller.stl`) — 72 × 48 × 1.60 mm reference board with Ø 3.2 mm mounting holes, MCU, USB-C port, 2 × 8 GPIO header, and tactile reset switch.
- **Cantilever Snap-Fit Lid** (`snap_fit_lid.stl`) — Flush chamfered cover with six stadium cooling vents and four linearly tapered cantilever clips (25° entry ramp, 45° retention ledge, 0.08 mm creep-relief gap).

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/02_section_plane_cutaway.png" alt="Real-Time GPU Section Plane Cutaway" />
      <br />
      <b>Real-Time GPU Section Plane</b><br />
      <sub>Slices along X, Y, or Z with Flip to inspect snap hooks inside the 45° catch grooves and PCB fit.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/03_measure_light_studio.png" alt="Light Studio and 3D Raycast Measurement" />
      <br />
      <b>Light Studio &amp; 3D Raycast Measure</b><br />
      <sub>One-click Dark / Light Neutral Zinc toggle with live point-to-point metrology (Dist, ΔX, ΔY, ΔZ).</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/04_xray_notes_inspection.png" alt="X-Ray Mode and Progressive-Disclosure Notes" />
      <br />
      <b>X-Ray Inspection &amp; Collapsible Notes</b><br />
      <sub>Translucent surfaces with cached 22° crease edges alongside a quiet 1-line micro-spec pill.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/01_full_studio_dark.png" alt="Exploded Assembly and Orientation Gizmo" />
      <br />
      <b>Exploded Assembly &amp; 3D Gizmo</b><br />
      <sub>60 FPS explode slider, clickable 104 px orientation gizmo, Persp / Ortho toggle, and local STL drop.</sub>
    </td>
  </tr>
</table>

### Studio Capabilities

| Capability | Summary |
|---|---|
| **Offline Three.js Engine** | Inline classic-IIFE MIT Three.js r170 (`OrbitControls` + `STLLoader`) with lazy gzipped binary STL decoding — zero CDN requests, CSP and `file://` safe |
| **Display & Materials** | Edges, Shaded, Wireframe, and X-Ray modes with PBR surface finishes (PLA Matte, PLA Silk, Anodized Aluminum) and OKLCH Okabe-Ito colorblind-safe part colors |
| **Camera & Navigation** | Clickable 3D orientation gizmo (±X, ±Y, ±Z, ISO), Perspective / Orthographic (`O`), FOV-aware Fit (`F`), and floating zoom bar |
| **Metrology & Verification** | Live bounding envelope (mm / in), signed volume (cm³), PLA mass (g), triangle count, 256 × 256 mm print-bed outline, and 3D raycast measure (`M`) |

---

## Engineering Principles

### Textbook Snap-Fit & Compliant Joints
Encodes Bonenberger, BASF, and Bayer cantilever guidelines in [`references/snap_fit_handbook.md`](references/snap_fit_handbook.md): concave root fillets (R / h ≥ 0.6 to reduce stress concentration Kₜ from > 3.0 to ~1.35), circular keyhole relief slots, linearly tapered cantilever beams (safety factor ≥ 2.5×), asymmetric entry (20°–30°) and support-free retention (40°–45°) ramps, plus 0.04–0.08 mm relaxed seated gaps to prevent thermoplastic creep.

### Zero-Support FDM DfAM
Encodes practical printability rules in [`references/dfam_fdm_playbook.md`](references/dfam_fdm_playbook.md): dead-flat bed contact with external vertical retention (zero bridged underside pockets), Pin-and-Slot GD&T tolerance stackups verified after 0.15 mm/side elephant's-foot squish, exact nozzle-width wall multiples (2.10 mm = 5 × 0.42 mm), dual 0.20 / 0.28 mm Z-layer heights, and unibody waffle hollowing (~30–50% material savings).

### Automated Verification Gate
Every generated CAD deliverable is verified programmatically before handoff:
- **Watertight & overhang scan** — 0 open edges, 0 non-manifold edges, and 0 downward-facing triangles above Z = 0.01 mm for flat-bed parts.
- **Analytical STEP AP214 B-Rep check** — 0 dangling references, 0 broken loops, and verified manifold solid topology.
- **Assembly clearance check** — World-space verification of 0.00 mm solid overlap and ≥ 2.5 mm batch-plate spacing.

---

## Repository Layout

```text
cad-engineering-skill/
├── SKILL.md                             # Core agent workflow & verification gates
├── docs/images/                         # Studio screenshots for documentation
├── examples/snap_fit_enclosure/
│   ├── build_enclosure.py               # Pure-Python 3-part CAD generator
│   ├── scenes_config.json               # Multi-part explodable viewer config
│   └── stl/                             # Watertight binary STLs (base, PCB, lid)
├── references/
│   ├── dfam_fdm_playbook.md             # FDM tolerances, nozzle & layer rules
│   └── snap_fit_handbook.md             # Cantilever snap-fit design equations
├── assets/
│   ├── threejs_cad_viewer_template.html # Offline Three.js CAD Inspector template
│   └── webgl2_cad_viewer_template.html  # Zero-dependency WebGL2 fallback viewer
└── scripts/
    └── bundle_threejs_viewer.py         # Single-file offline HTML bundler
```

---

## Quickstart

1. Generate and verify the showcase STLs (Python 3.12 standard library only — no `pip` installs):

```bash
python3 examples/snap_fit_enclosure/build_enclosure.py
```

2. Place MIT Three.js (`three.module.min.js`, `OrbitControls.js`, `STLLoader.js`) in `./vendor/three/` and bundle a standalone offline viewer:

```bash
python3 scripts/bundle_threejs_viewer.py \
  --vendor-dir ./vendor/three \
  --stl-dir ./examples/snap_fit_enclosure/stl \
  --template ./assets/threejs_cad_viewer_template.html \
  --config ./examples/snap_fit_enclosure/scenes_config.json \
  --out ./enclosure_inspector.html
```

Open `enclosure_inspector.html` directly in any browser — no build step, local server, or external CDN required.

---

## License

Released under the [MIT License](LICENSE).
