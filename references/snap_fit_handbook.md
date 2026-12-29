# Plastic Snap-Fit Engineering Reference (FDM & Injection Molding)

Synthesized from standard mechanical & polymer design references:
- **Paul R. Bonenberger**, *The First Snap-Fit Handbook* (Hanser)
- **BASF**, *Snap-Fit Design Manual*
- **Bayer / Covestro**, *Snap-Fit Joints for Plastics: A Design Guide*
- **Paul A. Tres**, *Designing Plastic Parts for Assembly* (Hanser)
- **Budynas & Nisbett**, *Shigley's Mechanical Engineering Design*

---

## 1. Core Design Principles

1. **Separate Locators from Locks (Bonenberger):** Rigid walls/dovetail shoulders carry in-plane shear and tension; compliant cantilever arms exist solely to deflect elastically and retain along the assembly axis.
2. **Eliminate ALL Sharp Corners (`R / h >= 0.6`, Bayer/Shigley):**
   - Sharp 90° roots create stress concentration factors `K_t > 3.0` (fracture initiation in PLA).
   - Smooth root fillets with `R / h >= 0.6` reduce `K_t` to `~1.35`.
   - Use circular **keyhole stress-relief roots** at the base of split slots and round all mating head & socket corners (`R >= 1.2 mm`).
3. **Taper Cantilever Beams (`h_tip = 0.50–0.75 * h_root`, BASF/Bayer):**
   - Uniform cantilevers concentrate 100% of bending strain at the root.
   - Linearly tapering beam thickness distributes outer-fiber strain uniformly, boosting allowable deflection by **40–60%** (or reducing peak root strain by **~25–35%**).
   - Keep aspect ratio `L / h_avg` between **5:1 and 10:1**.
4. **Asymmetric Entry vs. Retraction Angles (BASF):**
   - Gentle entry ramp (`alpha = 20°–30°`) minimizes assembly effort.
   - Steeper retention ramp (`beta = 40°–60°` for releasable joints; `<= 45°` for support-free FDM; `90°` for permanent locks) boosts holding force.
5. **Zero Residual Seated Stress (Anti-Creep):**
   - Thermoplastics (especially PLA) undergo viscoelastic creep under constant load. Always leave `0.04–0.08 mm` relaxed gap inside the seated detent pocket so the beam returns to zero strain once assembled.
6. **FDM Layer Orientation:**
   - Orient cantilever beams flat in the **XY build plane** so continuous filament strands run along the bending axis (never load Z-layer adhesion in bending!).

---

## 2. Equations (Rectangular Cantilever Beam)

- **Uniform beam peak nominal strain:**
  $$\varepsilon_{\text{nom}} = \frac{3 \, h_0 \, \delta}{2 \, L^2}$$
- **Tapered beam peak local strain (including root `K_t`):**
  $$\varepsilon_{\text{peak}} = K_{\text{taper}} \cdot K_t \cdot \frac{3 \, h_0 \, \delta}{2 \, L^2}$$
  where `K_taper ≈ 0.70–0.75` for `h1/h0 ≈ 0.65–0.75` (`0.50` for `h1/h0 = 0.50`) and `K_t ≈ 1.0 + 0.21 / (R/h)` (`~1.35` at `R/h = 0.6`).
- **Normal deflection force (per arm):**
  $$F_n = \frac{E \, b \, h_{\text{avg}}^3}{4 \, L^3} \, \delta$$
- **Assembly / disassembly force (per arm, friction `mu ≈ 0.20` for PLA):**
  $$F = F_n \, \frac{\mu + \tan \alpha}{1 - \mu \tan \alpha} = F_n \, \tan(\alpha + \arctan \mu)$$

---

## 3. FDM Material Limits & Clearance Defaults (0.4 mm Nozzle, 0.20 mm Layers)

| Filament | Elastic Modulus `E` | Yield Strain | Target Design Peak Strain (w/ `K_t`) | Typical Sliding Clearance (Bambu A1 / CoreXY) |
|---|---|---|---|---|
| **PLA / PLA+** | ~3,000 MPa | ~2.0% | **<= 0.75%** (SF >= 2.6×) | **0.18 mm / side** |
| **PETG** | ~2,100 MPa | ~3.5% | **<= 1.40%** (SF >= 2.5×) | **0.20 mm / side** |
| **ABS / ASA** | ~2,200 MPa | ~2.5% | **<= 1.00%** (SF >= 2.5×) | **0.20 mm / side** |
| **Nylon (PA)** | ~1,600 MPa | ~4.0%+ | **<= 1.80%** (SF >= 2.2×) | **0.22 mm / side** |
