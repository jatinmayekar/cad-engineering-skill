# `cad-engineering` — Open-Source Mechanical CAD & DfAM Skill for LLM Agents

A vendor-neutral, production-tested **AI agent skill** for mechanical CAD design, zero-support FDM 3D printing (DfAM), textbook plastic snap-fit engineering, analytical B-Rep STEP/STL/3MF/DXF verification, and interactive 3D CAD inspection (**Offline MIT Three.js + Native WebGL2**).

Compatible with **Google Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the `SKILL.md` convention.

![CAD Inspector — Offline Three.js Studio (Full Screenshot)](docs/images/01_full_studio_dark.png)
*Full studio view of the included open-source **Parametric Snap-Fit Electronics Enclosure** showcase (`examples/snap_fit_enclosure/`) rendered in the offline MIT Three.js CAD Inspector (`0` CDN calls, `~48 ms` startup).*

---

## Feature Showcase (Open-Source Snap-Fit Electronics Enclosure)

To demonstrate the full skill workflow end-to-end, [`examples/snap_fit_enclosure/build_enclosure.py`](examples/snap_fit_enclosure/build_enclosure.py) generates a 3-part mechanical assembly in pure Python 3.12 stdlib (**100% watertight, `0` open/non-manifold edges, `0.00 mm` overlap**):
- **Base Housing (`enclosure_base.stl`)** — `2.10 mm` walls (`5 × 0.42 mm` nozzle widths), `0.40 mm` elephant's-foot chamfer, elongated M4 mounting ears, `4×` hollow M3 PCB standoffs (`58 × 40 mm` pitch), and a `45°` support-free internal snap catch groove.
- **Controller PCB Reference (`pcb_controller.stl`)** — `72 × 48 × 1.60 mm` board with `Ø 3.2 mm` M3 clearance holes, MCU, USB-C, `2×8` GPIO header, and tactile reset switch.
- **Cantilever Snap-Fit Lid (`snap_fit_lid.stl`)** — Flush chamfered cover with `6` stadium cooling vents and `4` linearly tapered cantilever snap-fit clips (`25°` entry ramp, `45°` retention ledge, `0.08 mm` creep-relief gap).

### 1. Real-Time GPU Section Plane Cutaway (`X` / `Y` / `Z` + `Flip`)
Slice cleanly through multi-part assemblies on the GPU to audit snap-fit hook engagement, internal clearances, wall thickness, and fastener bosses — here slicing at `X = +18 mm` directly through both cantilever snap clips locked into the `45°` base catch grooves:

![Real-Time GPU Section Plane Cutaway](docs/images/02_section_plane_cutaway.png)

### 2. Light Studio Theme + 3D Point-to-Point Raycast Measure (`M`)
Switch seamlessly between achromatic **Dark Studio** and **Light Studio** (shadcn/ui Neutral Zinc chrome + OKLCH Okabe-Ito colorblind-safe part palette), and click any two surfaces on the 3D mesh for live Euclidean `Dist` and `ΔX / ΔY / ΔZ` metrology in `mm` or `in`:

![Light Studio and 3D Point-to-Point Raycast Measure Tool](docs/images/03_measure_light_studio.png)

### 3. X-Ray Internal Inspection + Progressive-Disclosure Notes
Inspect internal cantilever snap hooks, PCB standoffs, and clearance envelopes through translucent X-Ray surfaces with cached `EdgesGeometry` crease lines, paired with a Tufte-style 1-line micro-spec pill and collapsible engineering notes popover:

![X-Ray Internal Inspection and Engineering Notes Popover](docs/images/04_xray_notes_inspection.png)

### Built-In CAD Studio Controls
| Feature | Details |
|---|---|
| **Zero-CDN Offline Engine** | Inline classic-IIFE MIT Three.js `r170` (`OrbitControls` + `STLLoader`) + lazy gzipped binary STL decoding (`0` network calls, CSP & `file://` safe) |
| **Display Modes** | `Edges` (`EdgesGeometry` 22° crease lines), `Shaded`, `Wire`, `X-Ray` + PBR surface finishes (`PLA Matte`, `PLA Silk`, `Anodized Alu`) |
| **Camera & Navigation** | Clickable `104 px` 3D Orientation Gizmo (`±X / ±Y / ±Z / ISO`), `Persp / Ortho` (`O`), FOV-aware `Fit` (`F`), floating zoom bar |
| **Metrology & Fit** | Live bounding envelope (`mm`/`in`), signed mesh volume (`cm³`), PLA mass (`g`), triangle count, `256 × 256 mm` print-bed toggle, drag-and-drop local `.STL` loader |

---

## What's Inside

```text
cad-engineering-skill/
├── SKILL.md                                  # Core agent workflow, standards & verification gates
├── docs/images/                              # Full & feature studio screenshots
├── examples/snap_fit_enclosure/
│   ├── build_enclosure.py                    # Pure-Python parametric 3-part CAD generator + verifier
│   ├── scenes_config.json                    # Multi-part explodable assembly config for the viewer
│   └── stl/                                  # Verified watertight binary STLs (base, PCB, lid)
├── references/
│   ├── dfam_fdm_playbook.md                  # PLA/PETG tolerance tables, elephant's-foot budgets, nozzle/layer matching
│   └── snap_fit_handbook.md                  # Bonenberger / BASF / Bayer cantilever snap-fit equations
├── assets/
│   ├── threejs_cad_viewer_template.html      # Offline-ready MIT Three.js CAD Inspector (Tufte + shadcn + OKLCH)
│   └── webgl2_cad_viewer_template.html       # Zero-dependency Native WebGL2 + GLSL ES 3.00 CAD Inspector
└── scripts/
    └── bundle_threejs_viewer.py              # Bundles MIT Three.js + STL folder (+ optional --config) into 1 offline HTML
```

---

## Key Engineering Principles Encoded

### 1. Textbook Snap-Fit & Compliant Joint Design (`references/snap_fit_handbook.md`)
- Concave root fillets (`R / h >= 0.6`, dropping stress concentration `K_t` from `> 3.0` to `~1.35`) + circular keyhole relief slots.
- Linearly tapered cantilever beams (`h_tip ≈ 0.55–0.75 · h_root`) with peak-strain safety factor `>= 2.5×`.
- Asymmetric entry (`20°–30°`) vs. retention (`40°–45°`, support-free) ramps + `0.04–0.08 mm` relaxed seated gap to prevent thermoplastic creep.

### 2. Zero-Support, Fast, Low-Material FDM DfAM (`references/dfam_fdm_playbook.md`)
- **Zero-overhang / Zero-bridge rule:** Avoid bridged underside pockets under flat trays/enclosures; use dead-flat bed contact + external vertical cradle-lock retention (`0` overhanging triangles above `Z = 0`).
- **Pin-and-Slot GD&T + Elephant's-Foot Stackup:** Tight datum (`+0.20–0.22 mm/side`) paired with a float locator (`+0.40–0.42 mm/side`) to absorb shrinkage and multi-part drift; worst-case clearance verified after `0.15 mm/side` first-layer squish.
- **Nozzle-width & layer-height alignment:** Exact wall multiples (`2.10 mm = 5 × 0.42 mm` → zero slow gap-fill) and dual `0.20 / 0.28 mm` Z-heights (`2.80`, `4.20`, `5.60`, `8.40 mm`).
- **Unibody consolidation & waffle hollowing:** Integral standoffs + rear orthogrid pockets (`~30%` less filament) + skeletonized sight-window alignment jigs (`~50%` less filament).

### 3. Automated Verification Gate
Every deliverable is checked programmatically before handoff:
- **STL integrity & zero-overhang scan:** Watertight mesh (`0` open/non-manifold edges) + `0` downward-facing triangles (`nz < -0.01`) above `Z = 0.01 mm` for flat-bed parts.
- **Analytical STEP AP214 B-Rep check:** `0` dangling references, `0` non-manifold edges, `0` broken loops (`valid_manifold_brep: True`).
- **3D assembly clearance:** World-space check proving `0.00 mm` solid overlap and batch-plate spacing `>= 2.5 mm`.

---

## Quickstart: Run the Showcase & Bundle Your Own Viewer

1. Regenerate and verify the example STLs (Python 3.12 stdlib only — zero `pip` installs):

```bash
python3 examples/snap_fit_enclosure/build_enclosure.py
```

2. Place MIT Three.js (`three.module.min.js`, `OrbitControls.js`, `STLLoader.js`) in `./vendor/three/` and bundle into a standalone offline HTML inspector:

```bash
python3 scripts/bundle_threejs_viewer.py \
  --vendor-dir ./vendor/three \
  --stl-dir ./examples/snap_fit_enclosure/stl \
  --template ./assets/threejs_cad_viewer_template.html \
  --config ./examples/snap_fit_enclosure/scenes_config.json \
  --out ./enclosure_inspector.html
```

Open `enclosure_inspector.html` directly in any browser or sandboxed preview — **zero build step, zero server, zero CDN required**.

---

## License

[MIT](./LICENSE)
