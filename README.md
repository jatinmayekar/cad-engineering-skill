# `cad-engineering` — Open-Source Mechanical CAD & DfAM Skill for LLM Agents

A vendor-neutral, production-tested **AI agent skill** for mechanical CAD design, zero-support FDM 3D printing (DfAM), textbook plastic snap-fit engineering, analytical B-Rep STEP/STL/3MF/DXF verification, and interactive 3D CAD inspection (**Offline MIT Three.js + Native WebGL2**).

Compatible with **Google Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the `SKILL.md` convention.

---

## What's Inside

```text
cad-engineering-skill/
├── SKILL.md                                  # Core agent workflow, standards & verification gates
├── references/
│   ├── dfam_fdm_playbook.md                  # PLA/PETG tolerance tables, elephant's-foot budgets, nozzle/layer matching
│   └── snap_fit_handbook.md                  # Bonenberger / BASF / Bayer cantilever snap-fit equations
├── assets/
│   ├── threejs_cad_viewer_template.html      # Offline-ready MIT Three.js CAD Inspector (Tufte + shadcn + OKLCH)
│   └── webgl2_cad_viewer_template.html       # Zero-dependency Native WebGL2 + GLSL ES 3.00 CAD Inspector
└── scripts/
    └── bundle_threejs_viewer.py              # Bundles MIT Three.js + STL folder into a single offline, CSP-safe HTML
```

---

## Key Engineering Principles Encoded

### 1. Textbook Snap-Fit & Compliant Joint Design (`references/snap_fit_handbook.md`)
- Concave root fillets (`R / h >= 0.6`, dropping stress concentration `K_t` from `> 3.0` to `~1.35`) + circular keyhole relief slots.
- Linearly tapered cantilever beams (`h_tip ≈ 0.55–0.75 · h_root`) with peak-strain safety factor `>= 2.5×`.
- Asymmetric entry (`20°–30°`) vs. retention (`40°–45°`, support-free) ramps + `0.04–0.08 mm` relaxed seated gap to prevent thermoplastic creep.

### 2. Zero-Support, Fast, Low-Material FDM DfAM (`references/dfam_fdm_playbook.md`)
- **Zero-overhang / Zero-bridge rule:** Avoid bridged underside pockets under flat trays/enclosures; use dead-flat bed contact + external vertical cradle-lock retention (`0` overhanging triangles above `Z = 0`).
- **Pin-and-Slot GD&T + Elephant's-Foot Stackup:** Tight datum (`+0.20–0.22 mm/side`) paired with a float locator (`+0.40–0.42 mm/side`) to absorb shrinkage and multi-tile seam drift; worst-case clearance verified after `0.15 mm/side` first-layer squish.
- **Nozzle-width & layer-height alignment:** Exact wall multiples (`2.10 mm = 5 × 0.42 mm` → zero slow gap-fill) and dual `0.20 / 0.28 mm` Z-heights (`2.80`, `4.20`, `5.60`, `8.40 mm`).
- **Unibody consolidation & rear waffle hollowing:** Integral standoffs + rear orthogrid pockets (`~30%` less filament) + skeletonized sight-window alignment jigs (`~50%` less filament).

### 3. Automated Verification Gate
Every deliverable is checked programmatically before handoff:
- **STL integrity & zero-overhang scan:** Watertight mesh (`0` open/non-manifold edges) + `0` downward-facing triangles (`nz < -0.01`) above `Z = 0.01 mm` for flat-bed parts.
- **Analytical STEP AP214 B-Rep check:** `0` dangling references, `0` non-manifold edges, `0` broken loops (`valid_manifold_brep: True`).
- **3D assembly clearance:** World-space vertex check proving `0.00 mm` solid overlap and batch-plate spacing `>= 2.5 mm`.

### 4. Dual-Engine Interactive 3D CAD Viewers (Tufte · shadcn/ui · OKLCH)
- **Offline MIT Three.js Inspector (`scripts/bundle_threejs_viewer.py` + `assets/threejs_cad_viewer_template.html`):**
  - Bundles `three.module.min.js` + `OrbitControls` + `STLLoader` inline as **classic IIFEs** (`0` external CDN requests, `0` CSP / `file://` CORS failures, `~37 ms` init).
  - Lazy-decodes gzip+base64 embedded binary `.stl` files on demand and caches `BufferGeometry` + `EdgesGeometry(geom, 22)` for 60 FPS explode & GPU section clipping.
  - Studio UX: achromatic **shadcn Neutral Zinc** dark/light toggle, **OKLCH Okabe-Ito** colorblind-safe part palette, `PCFSoftShadowMap` ground contact shadows, clickable `104 px` 3D Orientation Gizmo, progressive-disclosure Section Plane, 1-line micro-spec pill, and **3D Raycast Point-to-Point Measure (`M`)**.
- **Native WebGL2 Inspector (`assets/webgl2_cad_viewer_template.html`):** Ultra-lightweight, zero-dependency fallback when no local Three.js vendor files are present.

---

## Quickstart: Bundle Your Own Offline Three.js CAD Viewer

1. Download MIT Three.js (`three.module.min.js`, `OrbitControls.js`, `STLLoader.js`) into `./vendor/three/`.
2. Run the bundler against any folder of binary `.stl` files:

```bash
python3 scripts/bundle_threejs_viewer.py \
  --vendor-dir ./vendor/three \
  --stl-dir ./stl \
  --template ./assets/threejs_cad_viewer_template.html \
  --out ./cad_inspector.html
```

Open `cad_inspector.html` directly in any browser or sandboxed preview — **zero build step, zero server, zero CDN required**.

---

## License

[MIT](./LICENSE)
