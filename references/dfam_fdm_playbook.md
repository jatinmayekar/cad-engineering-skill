# DfAM & Tolerance Playbook for FDM 3D Printing (PLA / PETG)

Reference rules distilled for high-speed, zero-support, production-clean mechanical parts on modern bed-slinger and CoreXY FDM printers (Bambu Lab A1 / P1 / X1, Prusa MK4 / Core One) with `0.40 mm` nozzles.

---

## 1. Tolerance Stackup & Elephant's-Foot Budgets (`0.40 mm` Nozzle, PLA)

| Fit Type | Nominal Per-Side Clearance | Worst-Case Margin (after `0.15 mm/side` Elephant's Foot) | Typical Application |
| :--- | :---: | :---: | :--- |
| **Tight Sliding Datum** | `0.18 – 0.22 mm` | `+0.03 – 0.07 mm/side` (`+0.06 – 0.14 mm` total) | Left Pin-and-Slot bracket rail/cheek, alignment jig pins (`Ø 6.18` in `Ø 6.50` = `0.16 mm/side` + chamfered mouths) |
| **Pin-and-Slot Float** | `0.38 – 0.42 mm` | `+0.23 – 0.27 mm/side` | Second mating bracket channel/cheek — absorbs `±0.40 mm` multi-tile seam error & FDM thermal shrinkage |
| **Axial Stop / Drop-In** | `0.25 mm` | `+0.10 mm` | Tray front wall against upturned bracket cradle hook; hook neck span vs. board thickness |
| **Shadow Gap (Tiled Panels)** | `0.20 mm/side` (`0.40 mm` seam) | Prevents edge-to-edge collision | Modular wall panels aligned by hole-grid jig — guarantees zero cumulative pitch drift across 10+ tiles |
| **Bed-Side Hole Relief** | `0.50 mm × 45°` chamfer | Eliminates first-layer squish narrowing | All functional holes, countersinks, and alignment bores touching `Z = 0` |

### Pin-and-Slot GD&T Rule
Whenever one rigid part bridges two separate mounting points (e.g., a shelf resting on two brackets across two pegboard tiles):
- **Locator A (Datum):** Tight `±0.20–0.22 mm` clearance controls position cleanly with no rattle.
- **Locator B (Float):** Widened `±0.40–0.42 mm` clearance along the span axis absorbs printer calibration error, filament shrinkage (`~0.2–0.4%` for PLA), and tile seam tolerance so assembly **never binds**.

---

## 2. Zero-Bridge, Zero-Overhang Design Patterns

| Common Trap | Failure Mode | Zero-Bridge DfAM Fix |
| :--- | :--- | :--- |
| Blind underside pockets under a flat tray floor | Slicer flags floating ceilings or produces droopy/messy bridged strands | Keep tray bottom **100% solid & dead-flat**; move X/Y capture to **external vertical front cheeks (`0°` overhang) + upturned bracket cradle hooks** |
| Tall vertical print just to preserve a front lip | `400` layers (`Z = 80 mm`), forced brim, bed-slinger ringing, minimum-layer-time slowdown | Print **flat bottom-down (`Z = 8.4 mm`, 30 layers @ `0.28 mm`)** with a continuous 4-sided raised retaining rim (`0°` overhang, 0 supports, ~60% faster) |
| Separate standoffs + front clamp washers | Extra parts, tedious alignment, hardware clutter | Print **unibody face-down** (`Z = 0` = sleek PEI front face, integral rear legs growing UP, flush `45°` self-supporting front countersinks) |
| Solid thick slabs on large panels/jigs | Wasted PLA and long solid infill times | Hollow rear face with **orthogrid waffle pockets** (`~30%` mass cut) leaving full-depth bosses around load holes; skeletonize alignment jigs into **sight-window frames** (`~50%` mass cut + visual seam inspection) |

---

## 3. Nozzle-Width & Layer-Height Matching (Hidden Speed Multiplier)

Bambu Studio's default `0.40 mm` nozzle line width is **`0.42 mm`** (`0.45 mm` inner wall). Walls that are non-integer multiples trigger slow, high-vibration **gap-fill** zigzags on every layer.

- **Exact Wall Widths (`0.42 mm` line width):**
  - `1.68 mm` = 4 lines (lightweight dividers)
  - **`2.10 mm` = 5 lines** (ideal shelf rims, cradle cheeks, structural ribs — zero gap-fill!)
  - `2.52 mm` = 6 lines (heavy brackets/enclosure walls)
- **Exact Dual-Profile Z-Heights** (exact integer multiples of **BOTH** `0.20 mm` Standard AND `0.28 mm` Extra Draft!):
  - `1.40 mm` (`5 × 0.28` / `7 × 0.20`)
  - **`2.80 mm`** (`10 × 0.28` / `14 × 0.20`) — rigid flat tray floor
  - **`4.20 mm`** (`15 × 0.28` / `21 × 0.20`) — flat-printed hooks & shelf brackets
  - **`5.60 mm`** (`20 × 0.28` / `28 × 0.20`) — retaining rim height
  - **`8.40 mm`** (`30 × 0.28` / `42 × 0.20`) — complete rimmed shelf tray

### Truss Cutout Rule of Thumb
- On `4.2 mm` flat-printed brackets, **one single large rounded triangular cutout** (`R >= 2.0 mm` fillets, struts `>= 5.5 mm`) removes ~26–34% neutral-axis plastic while preserving >92% bending stiffness.
- Avoid Swiss-cheesing thin brackets with many small holes: the extra inner perimeter loops add travel time and can actually **increase** filament usage.

---

## 4. Recommended Bambu Studio Slicer Defaults (PLA Accessories)
- **Layer height:** `0.28 mm Extra Draft` for all XY-loaded flat brackets, hooks, and trays (~28% faster than `0.20 mm` with equal or better XY tensile strength).
- **Wall generator:** `Arachne`, **3 walls**, **15% Cross-Hatch or Gyroid infill**, **0 supports**, **0 brim**.
- **Batch plating:** Pack complete kits onto one `256 × 256 mm` `.3mf` plate (`>= 2.5 mm` part gap) to eliminate 5–7 minutes of repeated heating/bed-leveling per job.
