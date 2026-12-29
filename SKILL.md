---
name: cad-engineering
description: Standard mechanical CAD design, DfAM for fast zero-support 3D printing, textbook plastic snap-fit engineering, Pin-and-Slot GD&T tolerance stackup, STEP/STL/3MF/DXF generation, automated verification, and dual-engine Three.js / WebGL2 interactive CAD inspection for 3D printing, SolidWorks, and Onshape. Activate whenever designing, modifying, optimizing, verifying, or visually showcasing 3D-printable parts, enclosures, pegboards, shelves, brackets, snap-fit joints, or mechanical assemblies.
---

# Mechanical CAD Engineering, DfAM & Interactive Showcase Skill

Use this workflow whenever designing, optimizing, verifying, or showcasing mechanical CAD parts for 3D printing (Bambu Lab, Prusa, Voron, etc.) or desktop CAD (SolidWorks, Onshape, Fusion).

---

## 1. Mechanical Design & DfAM Standards

### A. Snap-Fit & Compliant Joint Standards
See `references/snap_fit_handbook.md` for full Bonenberger, BASF, Bayer/Covestro, Tres, and Shigley equations:
- **Eliminate sharp stress risers:** Concave root fillets (`R / h >= 0.6`, cutting `K_t` from `> 3.0` to `~1.35`), circular keyhole relief slots, rounded head corners, and convex lead-in funnels on mating sockets.
- **Taper cantilever arms:** Linearly taper thickness (`h_tip ≈ 0.55–0.75 * h_root`, `L / h_avg ∈ [5, 10]`) for uniform bending strain; maintain peak strain safety factor `>= 2.5×` (`PLA ε_allow ≈ 1.8–2.0%`).
- **Asymmetric entry/retention ramps & zero seated creep:** Gentler entry (`20°–30°`), steeper retraction (`40°–45°`, support-free), and `0.04–0.08 mm` relaxed seated gap so thermoplastics never creep under permanent load.
- **Print orientation:** Lay snap arms, hooks, and brackets flat in the XY build plane so continuous extrusions run along the bending axis; ship a ~15 min **fit test coupon** for tight interlocking joints.

### B. Zero-Support, Fast, Low-Material DfAM (FDM)
See `references/dfam_fdm_playbook.md` for exact tolerance tables and nozzle-width math:
- **Zero-overhang / Zero-bridge rule (never compromise print cleanliness):** Never add blind underside pockets or horizontal bridges under flat trays/enclosures if external vertical features can perform the lock. For solid-floor rimmed shelves/trays, print **dead-flat on the PEI bed** (`0` floor holes, `0` underside pockets, `0` bridges, `0` overhangs) and lock X/Y motion externally via **vertical Pin-and-Slot front cheeks + upturned bracket cradle hooks**.
- **Unibody consolidation + rear orthogrid hollowing:** Replace separate standoffs/spacers/washers with integral rear legs and flush `45°` countersinks printing face-down (`Z = 0` = sleek front face on PEI). Hollow non-structural rear zones with orthogrid/waffle pockets (`~30%` less filament) while keeping full-depth bosses around load-bearing holes.
- **Shadow-gap datum for tiled/modular assemblies:** Trim outer tile edges by `0.20 mm/side` (`0.40 mm` nominal seam gap) while holding the hole grid on exact pitch (`25.40 mm` US / metric) and aligning tiles with a **skeletonized sight-window alignment jig** → eliminates cumulative FDM expansion/shrinkage drift across large arrays.
- **Pin-and-Slot GD&T & elephant's-foot tolerance stackup:**
  - Never over-constrain two mating rails/pins with two tight slots. Use a **tight datum** (`+0.20–0.22 mm/side`) on one locator and a **float slot** (`+0.40–0.42 mm/side`) on the second locator to absorb shrinkage and across-seam variance.
  - Always verify worst-case mating fit **after subtracting `0.15 mm/side` first-layer elephant's foot** at `Z = 0`, and add `0.50 mm × 45°` anti-elephant's-foot chamfers on bed-side hole mouths and mating pin/lug tips.
- **Exact nozzle-width & layer-height matching (kills hidden print-time waste):**
  - Match thin walls to exact nozzle line-width multiples (for `0.40 mm` nozzle / `0.42 mm` default line width: **`2.10 mm` = 5 lines**, **`2.52 mm` = 6 lines**) to eliminate slow gap-fill zigzags.
  - Match flat Z-heights to exact multiples of `0.28 mm` and `0.20 mm` (e.g. `2.80`, `4.20`, `5.60`, `8.40 mm`) so functional XY-loaded parts slice cleanly at `0.28 mm Extra Draft` (~28% faster, zero XY strength loss).
- **Smart lightening cutouts & batch plates:** On flat brackets, use **one single rounded truss cutout** (`R >= 2.0 mm`, struts `>= 5.0 mm`) instead of multiple small holes (avoids extra inner-perimeter slowdown). Always generate a **packed single-job batch `.3mf` plate** to amortize printer heating/leveling overhead.

---

## 2. Multi-Format CAD Deliverables & Folder Hygiene

Keep workspaces tidy by separating active production files from superseded iterations:
- `current/` (`3mf/`, `stl/`, `step/`, `dxf/`): **ONLY** active production parts + packed batch `.3mf` plates.
- `archive/<version>/`: Deprecated prototypes preserved for history.
- **Required formats per active part:**
  1. **Print-ready:** Watertight Binary `.stl` + native `.3mf` (individual + packed multi-part build plate).
  2. **CAD-native:** Analytical B-Rep **ISO 10303-21 STEP AP214 (`.step`)** with true `PLANE`, `CYLINDRICAL_SURFACE`, and `CONICAL_SURFACE` faces + **2D `.dxf`** master sketches.
  3. **Parametric specs:** SolidWorks `equations.txt` + Onshape `variables.csv`.

---

## 3. Mandatory Automated Verification Gate

Never deliver CAD files or assemblies without running an automated verification script checking:
1. **Mesh & zero-overhang integrity:** Watertight STL (`0` open/non-manifold edges, positive signed volume), exact bed-fit bounds, and—for zero-support flat-bed parts—**`0` downward-facing overhang/bridge triangles (`nz < -0.01`) above `Z = 0.01 mm`**.
2. **STEP B-Rep topology:** `0` dangling `#id` references, every `EDGE_CURVE` shared exactly once `.T.` and once `.F.` (`0` non-manifold edges), `0` broken loops (`valid_manifold_brep: True`).
3. **3D assembly & kinematic verification:** Transform every sub-part vertex into world space to prove **`0.00 mm` solid overlap** at mated state (`e = 0`), verify tilt-and-pivot insertion clearance for hooks/brackets, verify worst-case clearances with `0.15 mm/side` elephant's foot, and verify `>= 2.5 mm` pairwise spacing on packed batch `.3mf` plates.

---

## 4. Dual-Engine Interactive 3D CAD Showcase Viewer

Never showcase CAD parts with crude placeholder boxes. Render an interactive 3D CAD Inspector displaying the **exact part geometry**, grouped into **Current** and collapsible **Archive** sections.

### Engine Selection Matrix: Offline-Bundled Three.js vs. Native WebGL2

| Environment / Use Case | Recommended Engine & Asset | Why |
| :--- | :--- | :--- |
| **Ultra-lightweight inline AI artifacts / no local Three.js vendor files** | **Native WebGL2 + GLSL ES 3.00** (`assets/webgl2_cad_viewer_template.html`) | ~35–105 KB self-contained, zero external files, instant startup in strict-CSP/offline iframes with hardware Z-buffer & GPU section clipping. |
| **Full PBR CAD inspection, 3D raycast measurement, or exact embedded STLs** *(works in BOTH strict-CSP previews AND local browsers!)* | **Offline-Bundled MIT Three.js** (`scripts/bundle_threejs_viewer.py` + `assets/threejs_cad_viewer_template.html`) | Bundles `three.module.min.js` + `OrbitControls` + `STLLoader` inline as **classic IIFEs** (`0` network calls, `~37 ms` init) with PBR materials, `EdgesGeometry(geom, 22)`, and interactive 3D `Raycaster` point-to-point metrology. |

### Critical Reliability & Performance Rules (Learned Pitfalls — Mandatory!)
1. **NEVER use external CDN `importmap` (`cdn.jsdelivr.net` / `unpkg`) in standalone HTML artifacts or `file://` viewers:** Strict CSP in preview iframes and `file://` CORS policies block external ES module imports, causing long hangs followed by a silent blank canvas. Always bundle MIT `three.module.min.js` + `OrbitControls.js` + `STLLoader.js` inline as classic IIFEs (using `scripts/bundle_threejs_viewer.py`) when producing standalone HTML, or use npm `three` inside a Vite/Next.js dev server.
2. **Lazy-decode embedded STLs on demand:** Compress exact production `.stl` files with gzip + base64 and decompress via `DecompressionStream('gzip')` **only when a part/assembly is selected** (do not decode every heavy `20k+`-tri STL on startup — initial shelf assembly renders in `< 50 ms`).
3. **Cache `BufferGeometry` + `EdgesGeometry` once per part:** Never call `new THREE.EdgesGeometry(geom, 22)` inside Explode slider or Section Plane event handlers — cache geometry & edges once and mutate `.position` / `.rotation` / `clippingPlanes` directly for 60 FPS interaction.
4. **Always wrap startup in `try/catch` with a visible HUD error banner:** Never fail silently to an empty canvas.

### Visual Design & UX Standards (Tufte · shadcn/ui · OKLCH / Okabe-Ito)
Apply these visual engineering principles to every CAD viewer so the 3D geometry is the undisputed hero:
- **Achromatic shadcn Neutral Zinc chrome + Dark/Light toggle:** Use pure neutral Zinc panels (`#09090b / #111114 / #18181b` dark; `#fafafa / #ffffff / #f4f4f5` light) with `1px` hairline dividers (`rgba(255,255,255,0.08)`), APCA-safe muted text (`>= 5.5:1`), and a Sun/Moon theme toggle — never tint UI chrome with colors that compete with 3D parts.
- **Perceptually uniform OKLCH Okabe-Ito part palette:** Color mating 3D parts using colorblind-safe, matched-lightness, restrained-chroma hues (e.g., Steel Blue `#4e80a8`, Sage Teal `#4a9b82`, Warm Ochre `#c89c46`, Terracotta `#d47348`) rather than harsh neon primaries; reserve high-chroma Rose (`#f43f5e`) strictly for active 3D measurements & alerts.
- **Tufte chrome reduction & progressive disclosure:** Group mutually exclusive modes (`Edges|Shaded|Wire|X-Ray`, `Persp|Ortho`, `mm|in`, `Off|X|Y|Z`) into shadcn `ToggleGroup` segmented pills + `ghost` icon buttons; hide the Section Plane slider until `X/Y/Z` is active; make the left sidebar collapsible (`[`); replace persistent prose boxes with a **1-line scannable micro-spec pill** + collapsible `ⓘ` Notes popover.
- **Clickable 3D Orientation Gizmo + exact FOV auto-fit + soft ground contact shadow:** Replace redundant 6-view toolbar buttons with a crisp clickable `104 px` 3D Orientation Gizmo (`+X/−X/+Y/−Y/+Z/−Z/ISO`); orient default Iso views toward the **front functional features**; compute FOV-based bounding-sphere fit distance (`radius / sin(minHalfFov) * 1.24`) so models never clip; ground models with `PCFSoftShadowMap` contact shadows and a part-centered low-opacity (`~12%`) grid + toggleable printer bed frame.

### Mandatory CAD Viewport Controls (Both Templates)
- **Display modes:** `Edges` (`22°` crease-angle feature edges — default), `Shaded`, `Wire`, `X-Ray`.
- **Navigation & zoom:** `Persp` ↔ `Ortho` (`O`), clickable **3D Orientation Gizmo** (`+X/−X/+Y/−Y/+Z/−Z/ISO`), `Fit` (`F`), floating `− / % / + / Fit` zoom pill, smooth wheel/trackpad zoom, 2-finger pinch-to-zoom & pan, and macro near-plane (`<= 0.05 mm`).
- **Inspection & metrology:** Progressive **GPU Section Plane (`Off | X | Y | Z` + Flip + Slider)**, **Assembly Explode** slider, **3D Point-to-Point Raycast Measure (`M`)**, PBR finish cycler, **`mm ↔ in`** `tabular-nums` metrology readout, toggleable printer bed frame, collapsible sidebar (`[`), and a **Local `.STL` File Loader** (binary & ASCII).
