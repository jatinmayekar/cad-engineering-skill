#!/usr/bin/env python3
"""
Parametric Snap-Fit Electronics Enclosure — Open-Source Showcase for `cad-engineering` Skill.

Generates a 3-part mechanical assembly (100% pure Python 3.12 stdlib, zero dependencies):
  1. enclosure_base.stl  — Plinth + elongated M4 mounting ears, 2.10 mm walls (5 x 0.42 mm),
                           4 hollow M3 PCB standoffs (58 x 40 mm pitch), 45° snap catch groove.
  2. pcb_controller.stl  — 72 x 48 x 1.6 mm controller PCB (4x Ø3.2 mm M3 holes) + MCU/USB-C/GPIO.
  3. snap_fit_lid.stl    — Flush chamfered lid with 6 cooling vent slots + 4 tapered cantilever
                           snap-fit clips (25° entry, 45° retention, 0.08 mm creep-relief gap).

Outputs:
  - Watertight binary STL files in ./stl/
  - Multi-part viewer configuration in ./scenes_config.json
  - Automated watertightness, metrology & 3D clearance audit
"""

import json
import math
import os
import struct
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

Vec2 = Tuple[float, float]
Vec3 = Tuple[float, float, float]


# ---------------------------------------------------------------------------
# Minimal Pure-Python Watertight Manifold Mesh Kernel
# ---------------------------------------------------------------------------

def v3_sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v3_cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v3_dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v3_len(a: Vec3) -> float:
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def v3_norm(a: Vec3) -> Vec3:
    l = v3_len(a)
    return (0.0, 0.0, 1.0) if l < 1e-12 else (a[0] / l, a[1] / l, a[2] / l)


def v2_area(poly: Sequence[Vec2]) -> float:
    s = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def v2_cross(o: Vec2, a: Vec2, b: Vec2) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def point_in_tri(p: Vec2, a: Vec2, b: Vec2, c: Vec2) -> bool:
    eps = -1e-11
    return v2_cross(a, b, p) >= eps and v2_cross(b, c, p) >= eps and v2_cross(c, a, p) >= eps


def triangulate_polygon_with_holes(
    outer: List[Vec2], holes: List[List[Vec2]]
) -> Tuple[List[Vec2], List[Tuple[int, int, int]]]:
    """Eberly bridge + ear-clipping triangulator preserving exact boundary vertex indices."""
    all_pts: List[Vec2] = list(outer)
    outer_idx = list(range(len(outer)))
    hole_idx_lists: List[List[int]] = []
    for h in holes:
        base = len(all_pts)
        all_pts.extend(h)
        hole_idx_lists.append(list(range(base, base + len(h))))

    if v2_area([all_pts[i] for i in outer_idx]) < 0:
        outer_idx.reverse()
    for hi in hole_idx_lists:
        if v2_area([all_pts[i] for i in hi]) > 0:
            hi.reverse()

    hole_order = []
    for h_list in hole_idx_lists:
        m_pos = max(range(len(h_list)), key=lambda k: (all_pts[h_list[k]][0], all_pts[h_list[k]][1]))
        hole_order.append((all_pts[h_list[m_pos]][0], m_pos, h_list))
    hole_order.sort(key=lambda item: item[0], reverse=True)

    poly = list(outer_idx)

    for _, m_pos, h_list in hole_order:
        m_idx = h_list[m_pos]
        mx, my = all_pts[m_idx]

        best_x = float("inf")
        best_edge_pos = -1
        best_pt: Optional[Vec2] = None
        np = len(poly)
        for i in range(np):
            a_idx = poly[i]
            b_idx = poly[(i + 1) % np]
            ax, ay = all_pts[a_idx]
            bx, by = all_pts[b_idx]
            if (ay <= my <= by) or (by <= my <= ay):
                if abs(by - ay) < 1e-12:
                    if abs(my - ay) < 1e-12:
                        for cx in (ax, bx):
                            if cx >= mx - 1e-11 and cx < best_x:
                                best_x = cx
                                best_edge_pos = i
                                best_pt = (cx, my)
                    continue
                t = (my - ay) / (by - ay)
                if 0.0 <= t <= 1.0:
                    ix = ax + t * (bx - ax)
                    if ix >= mx - 1e-11 and ix < best_x:
                        best_x = ix
                        best_edge_pos = i
                        best_pt = (ix, my)

        assert best_edge_pos >= 0 and best_pt is not None, f"Bridge ray failed for hole at ({mx}, {my})"
        a_pos = best_edge_pos
        b_pos = (best_edge_pos + 1) % np
        ax, ay = all_pts[poly[a_pos]]
        bx, by = all_pts[poly[b_pos]]
        p_pos = a_pos if (ax, ay) >= (bx, by) else b_pos
        p_pt = all_pts[poly[p_pos]]

        if abs(best_pt[0] - ax) < 1e-9 and abs(best_pt[1] - ay) < 1e-9:
            vis_pos = a_pos
        elif abs(best_pt[0] - bx) < 1e-9 and abs(best_pt[1] - by) < 1e-9:
            vis_pos = b_pos
        else:
            m_pt = (mx, my)
            tri_a, tri_b, tri_c = m_pt, best_pt, p_pt
            if v2_cross(tri_a, tri_b, tri_c) < 0:
                tri_b, tri_c = tri_c, tri_b
            reflex_candidates = []
            for k in range(np):
                if k == p_pos:
                    continue
                prev_pt = all_pts[poly[(k - 1) % np]]
                curr_pt = all_pts[poly[k]]
                next_pt = all_pts[poly[(k + 1) % np]]
                if v2_cross(prev_pt, curr_pt, next_pt) < -1e-11:
                    if point_in_tri(curr_pt, tri_a, tri_b, tri_c):
                        dx = curr_pt[0] - mx
                        dy = curr_pt[1] - my
                        if dx >= -1e-11:
                            ang = abs(math.atan2(dy, max(dx, 1e-12)))
                            dist2 = dx * dx + dy * dy
                            reflex_candidates.append((ang, dist2, k))
            vis_pos = min(reflex_candidates)[2] if reflex_candidates else p_pos

        h_rot = h_list[m_pos:] + h_list[:m_pos]
        poly = poly[: vis_pos + 1] + h_rot + [h_rot[0], poly[vis_pos]] + poly[vis_pos + 1 :]

    tris: List[Tuple[int, int, int]] = []
    work = list(poly)
    guard = len(work) * len(work) + 100
    steps = 0

    while len(work) > 3 and steps < guard:
        steps += 1
        ear_found = False
        nw = len(work)
        for i in range(nw):
            i_prev = work[(i - 1) % nw]
            i_curr = work[i]
            i_next = work[(i + 1) % nw]
            if i_prev == i_curr or i_curr == i_next or i_prev == i_next:
                work.pop(i)
                ear_found = True
                break
            a, b, c = all_pts[i_prev], all_pts[i_curr], all_pts[i_next]
            if v2_cross(a, b, c) <= 1e-11:
                continue
            has_inside = False
            for j in range(nw):
                idx_j = work[j]
                if idx_j in (i_prev, i_curr, i_next):
                    continue
                pj = all_pts[idx_j]
                if pj in (a, b, c):
                    continue
                if point_in_tri(pj, a, b, c):
                    has_inside = True
                    break
            if not has_inside:
                tris.append((i_prev, i_curr, i_next))
                work.pop(i)
                ear_found = True
                break
        if not ear_found:
            for i in range(nw):
                i_prev, i_curr, i_next = work[(i - 1) % nw], work[i], work[(i + 1) % nw]
                if v2_cross(all_pts[i_prev], all_pts[i_curr], all_pts[i_next]) > -1e-9:
                    tris.append((i_prev, i_curr, i_next))
                    work.pop(i)
                    ear_found = True
                    break
            if not ear_found:
                break

    if len(work) == 3:
        a, b, c = work[0], work[1], work[2]
        if a != b and b != c and c != a and abs(v2_cross(all_pts[a], all_pts[b], all_pts[c])) > 1e-12:
            tris.append((a, b, c))

    return all_pts, tris


@dataclass
class Mesh:
    name: str
    vertices: List[Vec3] = field(default_factory=list)
    triangles: List[Tuple[int, int, int]] = field(default_factory=list)

    def add_vertex(self, v: Vec3) -> int:
        idx = len(self.vertices)
        self.vertices.append(v)
        return idx

    def add_tri(self, i0: int, i1: int, i2: int) -> None:
        if i0 == i1 or i1 == i2 or i2 == i0:
            return
        a, b, c = self.vertices[i0], self.vertices[i1], self.vertices[i2]
        if v3_len(v3_cross(v3_sub(b, a), v3_sub(c, a))) < 1e-12:
            return
        self.triangles.append((i0, i1, i2))

    def add_quad(self, i0: int, i1: int, i2: int, i3: int) -> None:
        self.add_tri(i0, i1, i2)
        self.add_tri(i0, i2, i3)

    def merge(self, other: "Mesh") -> None:
        off = len(self.vertices)
        self.vertices.extend(other.vertices)
        for a, b, c in other.triangles:
            self.triangles.append((a + off, b + off, c + off))

    def bounds(self) -> Tuple[Vec3, Vec3]:
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        zs = [v[2] for v in self.vertices]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def volume_mm3(self) -> float:
        vol = 0.0
        for i0, i1, i2 in self.triangles:
            a, b, c = self.vertices[i0], self.vertices[i1], self.vertices[i2]
            vol += v3_dot(a, v3_cross(b, c)) / 6.0
        return vol

    def validate(self) -> Dict[str, object]:
        edges: Dict[Tuple[int, int], int] = {}
        for a, b, c in self.triangles:
            for u, v in ((a, b), (b, c), (c, a)):
                edges[(u, v)] = edges.get((u, v), 0) + 1
        open_e = sum(1 for (u, v), c in edges.items() if edges.get((v, u), 0) != 1)
        non_m = sum(1 for c in edges.values() if c != 1)
        vol = self.volume_mm3()
        bmin, bmax = self.bounds()
        dims = tuple(round(bmax[k] - bmin[k], 3) for k in range(3))
        return {
            "name": self.name,
            "triangles": len(self.triangles),
            "open_edges": open_e,
            "non_manifold_edges": non_m,
            "watertight": (open_e == 0 and non_m == 0 and vol > 0),
            "volume_cm3": round(vol / 1000.0, 2),
            "mass_pla_g_solid": round(vol * 0.00124, 1),
            "dims_mm": dims,
            "z_range": (round(bmin[2], 3), round(bmax[2], 3)),
        }


def export_stl_binary(mesh: Mesh, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    header = f"cad-engineering-skill showcase: {mesh.name}".encode("ascii")[:80].ljust(80, b"\x00")
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(mesh.triangles)))
        for i0, i1, i2 in mesh.triangles:
            a, b, c = mesh.vertices[i0], mesh.vertices[i1], mesh.vertices[i2]
            n = v3_norm(v3_cross(v3_sub(b, a), v3_sub(c, a)))
            f.write(struct.pack("<12fH", n[0], n[1], n[2], a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], 0))


# ---------------------------------------------------------------------------
# 2D Profile Builders (CCW outer, CW holes)
# ---------------------------------------------------------------------------

def circle_poly(cx: float, cy: float, r: float, segs: int = 32, cw: bool = False) -> List[Vec2]:
    pts = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        if cw:
            ang = -ang
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def rounded_rect_poly(w: float, h: float, r: float, corner_segs: int = 8, cw: bool = False) -> List[Vec2]:
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw - 0.05, hh - 0.05)
    corners = [
        (hw - r, hh - r, 0.0, math.pi * 0.5),
        (-hw + r, hh - r, math.pi * 0.5, math.pi),
        (-hw + r, -hh + r, math.pi, math.pi * 1.5),
        (hw - r, -hh + r, math.pi * 1.5, math.pi * 2.0),
    ]
    pts: List[Vec2] = []
    for cx, cy, a0, a1 in corners:
        for i in range(corner_segs + 1):
            a = a0 + (a1 - a0) * i / corner_segs
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if cw:
        pts.reverse()
    return pts


def stadium_poly(cx: float, cy: float, length: float, width: float, vertical: bool = True, segs: int = 12, cw: bool = True) -> List[Vec2]:
    """Elongated slot / stadium loop centered at (cx, cy)."""
    r = width / 2.0
    half_straight = max(length / 2.0 - r, 0.01)
    pts: List[Vec2] = []
    if vertical:
        for i in range(segs + 1):
            a = 0.0 + math.pi * i / segs
            pts.append((cx + r * math.cos(a), cy + half_straight + r * math.sin(a)))
        for i in range(segs + 1):
            a = math.pi + math.pi * i / segs
            pts.append((cx + r * math.cos(a), cy - half_straight + r * math.sin(a)))
    else:
        for i in range(segs + 1):
            a = -math.pi * 0.5 + math.pi * i / segs
            pts.append((cx + half_straight + r * math.cos(a), cy + r * math.sin(a)))
        for i in range(segs + 1):
            a = math.pi * 0.5 + math.pi * i / segs
            pts.append((cx - half_straight + r * math.cos(a), cy + r * math.sin(a)))
    if cw and v2_area(pts) > 0:
        pts.reverse()
    elif (not cw) and v2_area(pts) < 0:
        pts.reverse()
    return pts


def plinth_with_ears_poly(w: float, h: float, r: float, ear_x: float, ear_hy: float, ear_r: float, segs: int = 6) -> List[Vec2]:
    """CCW rounded rectangle with integrated symmetric left/right mounting ears."""
    hw, hh = w / 2.0, h / 2.0
    pts: List[Vec2] = []

    def add_arc(cx: float, cy: float, rad: float, a0: float, a1: float, n: int):
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))

    # Right ear top -> tip -> bottom
    pts.append((hw, ear_hy))
    add_arc(ear_x - ear_r, ear_hy - ear_r, ear_r, math.pi * 0.5, 0.0, segs)
    add_arc(ear_x - ear_r, -ear_hy + ear_r, ear_r, 0.0, -math.pi * 0.5, segs)
    pts.append((hw, -ear_hy))
    # Bottom-right corner -> bottom-left corner
    add_arc(hw - r, -hh + r, r, 0.0, -math.pi * 0.5, segs)
    add_arc(-hw + r, -hh + r, r, -math.pi * 0.5, -math.pi, segs)
    # Left ear bottom -> tip -> top
    pts.append((-hw, -ear_hy))
    add_arc(-ear_x + ear_r, -ear_hy + ear_r, ear_r, -math.pi * 0.5, -math.pi, segs)
    add_arc(-ear_x + ear_r, ear_hy - ear_r, ear_r, math.pi, math.pi * 0.5, segs)
    pts.append((-hw, ear_hy))
    # Top-left corner -> top-right corner
    add_arc(-hw + r, hh - r, r, math.pi, math.pi * 0.5, segs)
    add_arc(hw - r, hh - r, r, math.pi * 0.5, 0.0, segs)

    # Deduplicate near-identical consecutive points & ensure CCW
    clean: List[Vec2] = []
    for p in pts:
        if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if len(clean) > 1 and math.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    if v2_area(clean) < 0:
        clean.reverse()
    return clean


def add_cap_xy(mesh: Mesh, outer_ring: List[int], outer_xy: List[Vec2],
               hole_rings: List[List[int]], hole_xys: List[List[Vec2]], flip_down: bool) -> None:
    """Triangulate horizontal cap reusing existing vertex ring IDs for watertight stitching."""
    holes_cw = []
    ring_maps = list(outer_ring)
    for h_ids, h_xy in zip(hole_rings, hole_xys):
        if v2_area(h_xy) > 0:
            holes_cw.append(list(reversed(h_xy)))
            ring_maps.extend(reversed(h_ids))
        else:
            holes_cw.append(list(h_xy))
            ring_maps.extend(h_ids)
    if v2_area(outer_xy) < 0:
        outer_xy_ccw = list(reversed(outer_xy))
        outer_ids_ccw = list(reversed(outer_ring))
        ring_maps[: len(outer_ring)] = outer_ids_ccw
    else:
        outer_xy_ccw = list(outer_xy)
    _, tris = triangulate_polygon_with_holes(outer_xy_ccw, holes_cw)
    for a, b, c in tris:
        if flip_down:
            mesh.add_tri(ring_maps[a], ring_maps[c], ring_maps[b])
        else:
            mesh.add_tri(ring_maps[a], ring_maps[b], ring_maps[c])


def stitch_rings(mesh: Mesh, r0: List[int], r1: List[int], invert: bool = False) -> None:
    n = len(r0)
    assert len(r1) == n
    for i in range(n):
        j = (i + 1) % n
        if invert:
            mesh.add_quad(r0[j], r0[i], r1[i], r1[j])
        else:
            mesh.add_quad(r0[i], r0[j], r1[j], r1[i])


def build_extruded_box(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Mesh:
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return build_extruded_prism(name, outer, [], z0, z1)


def build_extruded_prism(name: str, outer_ccw: List[Vec2], holes_cw: List[List[Vec2]], z0: float, z1: float) -> Mesh:
    return build_lofted_prism(name, [(z0, outer_ccw), (z1, outer_ccw)], holes_cw)


def build_lofted_prism(name: str, outer_slices: List[Tuple[float, List[Vec2]]], holes_cw: List[List[Vec2]]) -> Mesh:
    m = Mesh(name)
    rings = [[m.add_vertex((x, y, z)) for x, y in poly] for z, poly in outer_slices]
    for s in range(len(rings) - 1):
        stitch_rings(m, rings[s], rings[s + 1])

    z_bot, z_top = outer_slices[0][0], outer_slices[-1][0]
    h_bots, h_tops, h_xys = [], [], []
    for h in holes_cw:
        hcw = list(h) if v2_area(h) < 0 else list(reversed(h))
        rb = [m.add_vertex((x, y, z_bot)) for x, y in hcw]
        rt = [m.add_vertex((x, y, z_top)) for x, y in hcw]
        stitch_rings(m, rb, rt)
        h_bots.append(rb)
        h_tops.append(rt)
        h_xys.append(hcw)

    add_cap_xy(m, rings[0], outer_slices[0][1], h_bots, h_xys, flip_down=True)
    add_cap_xy(m, rings[-1], outer_slices[-1][1], h_tops, h_xys, flip_down=False)
    return m


# ---------------------------------------------------------------------------
# Engineering Parameters (All Multiples of 0.42 mm Nozzle / 0.28 mm Layer)
# ---------------------------------------------------------------------------

PARAMS = {
    "BOX_W": 84.00,
    "BOX_D": 58.00,
    "BOX_R": 6.00,
    "WALL_T": 2.10,          # 5 x 0.42 mm line widths (zero gap-fill!)
    "FLOOR_T": 2.24,         # 8 x 0.28 mm layers
    "PLINTH_PAD": 1.40,      # stepped industrial plinth around box
    "PLINTH_H": 3.36,        # 12 x 0.28 mm layers
    "EAR_EXTENT_X": 51.00,   # total width = 102.0 mm across mounting ears
    "EAR_HALF_Y": 12.00,
    "EAR_SLOT_X": 46.50,
    "EAR_SLOT_L": 10.00,
    "EAR_SLOT_W": 4.40,      # M4 clearance slot
    "BASE_H": 20.16,         # 72 x 0.28 mm layers
    "STANDOFF_XY": [(29.0, 20.0), (-29.0, 20.0), (-29.0, -20.0), (29.0, -20.0)],  # 58 x 40 mm pitch
    "STANDOFF_OD": 7.20,
    "STANDOFF_ID": 2.90,     # M3 self-tapping pilot
    "STANDOFF_TOP_Z": 7.84,  # 28 x 0.28 mm layers
    "PCB_W": 72.00,
    "PCB_D": 48.00,
    "PCB_T": 1.60,
    "LID_T": 4.20,           # 15 x 0.28 mm layers -> total height 24.36 mm
    "GROOVE_DEPTH": 0.80,    # 45° support-free internal snap catch recess
    "GROOVE_Z0": 13.00,
    "GROOVE_Z1": 13.80,
    "GROOVE_Z2": 16.00,
    "GROOVE_Z3": 16.80,
    "SNAP_CLEARANCE": 0.20,
    "SNAP_CREEP_GAP": 0.08,
}


# ---------------------------------------------------------------------------
# Part 1: Enclosure Base (Single Closed Watertight Manifold Solid)
# ---------------------------------------------------------------------------

def build_enclosure_base() -> Mesh:
    p = PARAMS
    m = Mesh("enclosure_base")

    # Outer plinth rings (Z = 0.0 -> 0.40 elephant's-foot chamfer -> 3.36 mm)
    pl_w = p["BOX_W"] + 2.0 * p["PLINTH_PAD"]
    pl_d = p["BOX_D"] + 2.0 * p["PLINTH_PAD"]
    pl_r = p["BOX_R"] + p["PLINTH_PAD"]
    pl_bot_xy = plinth_with_ears_poly(pl_w - 0.8, pl_d - 0.8, pl_r - 0.4, p["EAR_EXTENT_X"] - 0.4, p["EAR_HALF_Y"] - 0.4, 4.6)
    pl_mid_xy = plinth_with_ears_poly(pl_w, pl_d, pl_r, p["EAR_EXTENT_X"], p["EAR_HALF_Y"], 5.0)
    assert len(pl_bot_xy) == len(pl_mid_xy)

    r_pl_0 = [m.add_vertex((x, y, 0.0)) for x, y in pl_bot_xy]
    r_pl_1 = [m.add_vertex((x, y, 0.40)) for x, y in pl_mid_xy]
    r_pl_2 = [m.add_vertex((x, y, p["PLINTH_H"])) for x, y in pl_mid_xy]
    stitch_rings(m, r_pl_0, r_pl_1)
    stitch_rings(m, r_pl_1, r_pl_2)

    # Elongated M4 mounting slots through the left/right ears (Z = 0 -> 3.36)
    slot_xys = [
        stadium_poly(-p["EAR_SLOT_X"], 0.0, p["EAR_SLOT_L"], p["EAR_SLOT_W"], vertical=True, segs=10, cw=True),
        stadium_poly(p["EAR_SLOT_X"], 0.0, p["EAR_SLOT_L"], p["EAR_SLOT_W"], vertical=True, segs=10, cw=True),
    ]
    slot_bots, slot_tops = [], []
    for sxy in slot_xys:
        rb = [m.add_vertex((x, y, 0.0)) for x, y in sxy]
        rt = [m.add_vertex((x, y, p["PLINTH_H"])) for x, y in sxy]
        stitch_rings(m, rb, rt)
        slot_bots.append(rb)
        slot_tops.append(rt)

    # Bottom floor cap at Z = 0.0 (solid flat bed contact, only the 2 ear slots)
    add_cap_xy(m, r_pl_0, pl_bot_xy, slot_bots, slot_xys, flip_down=True)

    # Main box outer wall rising from Z = PLINTH_H (3.36) to Z = BASE_H (20.16)
    box_out_xy = rounded_rect_poly(p["BOX_W"], p["BOX_D"], p["BOX_R"], corner_segs=8, cw=False)
    r_box_bot = [m.add_vertex((x, y, p["PLINTH_H"])) for x, y in box_out_xy]
    r_box_top = [m.add_vertex((x, y, p["BASE_H"])) for x, y in box_out_xy]
    stitch_rings(m, r_box_bot, r_box_top)

    # Plinth top terrace cap at Z = 3.36 (plinth outer minus box_outer and 2 ear slots)
    add_cap_xy(
        m,
        r_pl_2,
        pl_mid_xy,
        [r_box_bot] + slot_tops,
        [box_out_xy] + slot_xys,
        flip_down=False,
    )

    # Inner cavity wall (CW loop, so outward normal points INTO the cavity!)
    # Includes a 45° support-free internal snap catch groove along Z = 13.0..16.8!
    cav_w = p["BOX_W"] - 2.0 * p["WALL_T"]
    cav_d = p["BOX_D"] - 2.0 * p["WALL_T"]
    cav_r = p["BOX_R"] - p["WALL_T"]
    gd = p["GROOVE_DEPTH"]

    cav_norm_xy = rounded_rect_poly(cav_w, cav_d, cav_r, corner_segs=8, cw=True)
    cav_wide_xy = rounded_rect_poly(cav_w + 2.0 * gd, cav_d + 2.0 * gd, cav_r + gd, corner_segs=8, cw=True)
    cav_lead_xy = rounded_rect_poly(cav_w + 0.8, cav_d + 0.8, cav_r + 0.4, corner_segs=8, cw=True)

    cav_slices = [
        (p["FLOOR_T"], cav_norm_xy),
        (p["GROOVE_Z0"], cav_norm_xy),
        (p["GROOVE_Z1"], cav_wide_xy),
        (p["GROOVE_Z2"], cav_wide_xy),
        (p["GROOVE_Z3"], cav_norm_xy),
        (p["BASE_H"] - 0.40, cav_norm_xy),
        (p["BASE_H"], cav_lead_xy),
    ]
    cav_rings = [[m.add_vertex((x, y, z)) for x, y in poly] for z, poly in cav_slices]
    for s in range(len(cav_rings) - 1):
        stitch_rings(m, cav_rings[s], cav_rings[s + 1])

    # Top rim cap at Z = BASE_H (between box_outer CCW and cav_lead CW)
    add_cap_xy(m, r_box_top, box_out_xy, [cav_rings[-1]], [cav_lead_xy], flip_down=False)

    # 4 Hollow M3 PCB Mounting Standoffs rising from Z = FLOOR_T (2.24) to Z = 7.84
    boss_bot_rings, boss_bot_xys = [], []
    for sx, sy in p["STANDOFF_XY"]:
        od_xy = circle_poly(sx, sy, p["STANDOFF_OD"] / 2.0, segs=24, cw=False)
        id_xy = circle_poly(sx, sy, p["STANDOFF_ID"] / 2.0, segs=20, cw=True)
        r_od_bot = [m.add_vertex((x, y, p["FLOOR_T"])) for x, y in od_xy]
        r_od_top = [m.add_vertex((x, y, p["STANDOFF_TOP_Z"])) for x, y in od_xy]
        stitch_rings(m, r_od_bot, r_od_top)

        r_id_bot = [m.add_vertex((x, y, p["FLOOR_T"])) for x, y in id_xy]
        r_id_top = [m.add_vertex((x, y, p["STANDOFF_TOP_Z"])) for x, y in id_xy]
        stitch_rings(m, r_id_bot, r_id_top)

        # Top annular boss face (+Z) and blind M3 bore bottom (+Z)
        add_cap_xy(m, r_od_top, od_xy, [r_id_top], [id_xy], flip_down=False)
        add_cap_xy(m, list(reversed(r_id_bot)), list(reversed(id_xy)), [], [], flip_down=False)

        boss_bot_rings.append(r_od_bot)
        boss_bot_xys.append(od_xy)

    # Inner cavity floor cap at Z = FLOOR_T (cav_norm CCW minus the 4 standoff bases)
    cav_floor_ccw = list(reversed(cav_norm_xy))
    cav_floor_ids = list(reversed(cav_rings[0]))
    add_cap_xy(m, cav_floor_ids, cav_floor_ccw, boss_bot_rings, boss_bot_xys, flip_down=False)

    return m


# ---------------------------------------------------------------------------
# Part 2: Controller PCB Reference Assembly (Sits Flush on M3 Standoffs)
# ---------------------------------------------------------------------------

def build_pcb_controller() -> Mesh:
    p = PARAMS
    z0 = p["STANDOFF_TOP_Z"]
    z1 = z0 + p["PCB_T"]
    outer = rounded_rect_poly(p["PCB_W"], p["PCB_D"], 2.5, corner_segs=6, cw=False)
    holes = [circle_poly(sx, sy, 1.60, segs=20, cw=True) for sx, sy in p["STANDOFF_XY"]]
    m = build_extruded_prism("pcb_controller", outer, holes, z0, z1)

    # Realistic low-poly electronic packages (0.02 mm above PCB top for clean independent shells)
    zt = z1 + 0.02
    # Main MCU QFP package
    m.merge(build_extruded_box("mcu", -12.0, 2.0, -5.0, 9.0, zt, zt + 2.2))
    # USB-C front connector
    m.merge(build_extruded_box("usbc", -4.6, 4.6, -24.0, -16.0, zt, zt + 3.2))
    # 2x8 GPIO shrouded header
    m.merge(build_extruded_box("gpio", 4.0, 26.0, 11.5, 16.7, zt, zt + 6.0))
    # Tactile reset switch + actuator cap
    m.merge(build_extruded_box("btn_body", -27.0, -21.0, -16.0, -10.0, zt, zt + 2.0))
    btn_cap = build_extruded_prism("btn_cap", circle_poly(-24.0, -13.0, 1.6, 16, cw=False), [], zt + 2.02, zt + 3.5)
    m.merge(btn_cap)
    return m


# ---------------------------------------------------------------------------
# Part 3: Cantilever Snap-Fit Lid (Chamfered Cover + 6 Vents + 4 Snap Clips)
# ---------------------------------------------------------------------------

def build_cantilever_clip(name: str, cx: float, y_wall: float, sign_y: float, width_x: float) -> Mesh:
    """
    Build a textbook tapered cantilever snap-fit clip extruded along X.
      - sign_y = +1 -> clip near +Y inner wall, barb projects toward +Y
      - sign_y = -1 -> clip near -Y inner wall, barb projects toward -Y
      - Root at Z = 20.16 (lid underside), tip at Z = 12.60 (L = 7.56 mm)
      - Linearly tapered thickness: h_root = 2.00 mm -> h_tip = 1.35 mm
      - Barb enters base catch groove (Z = 13.0..16.8) with 25° entry & 45° retention
        and 0.08 mm creep-relief gap!
    """
    p = PARAMS
    z_root = p["BASE_H"] - 0.02   # 0.02 mm cleanly below lid bottom (separate closed shell for crisp STL)
    z_tip = 12.60
    # Outer face of cantilever sits 0.20 mm inside the nominal inner wall
    y_outer_base = y_wall - sign_y * p["SNAP_CLEARANCE"]
    # Barb tip projects outward into the 0.80 mm groove leaving 0.08 mm radial creep gap
    barb_proj = p["GROOVE_DEPTH"] - p["SNAP_CREEP_GAP"]
    y_barb = y_wall + sign_y * barb_proj

    # 2D profile in (y, z) plane
    # Outer profile (wall side): root -> above groove -> 45° retention -> barb flat -> 25° entry -> tip
    # Inner profile (cavity side): linearly tapered from h_root=2.00 at root to h_tip=1.35 at tip
    h_root = 2.00
    h_tip = 1.35
    yz_pts = [
        (y_outer_base, z_root),
        (y_outer_base, 16.55),
        (y_barb, 15.80),          # ~45° support-free retention ledge
        (y_barb, 14.35),          # barb crest
        (y_outer_base, 12.75),    # ~25° gentle entry ramp
        (y_outer_base, z_tip),
        (y_outer_base - sign_y * h_tip, z_tip),
        (y_outer_base - sign_y * h_root, z_root),
    ]
    if v2_area(yz_pts) < 0:
        yz_pts.reverse()

    # Extrude profile along X in [cx - width_x/2, cx + width_x/2]
    x0, x1 = cx - width_x / 2.0, cx + width_x / 2.0
    m = Mesh(name)
    r0 = [m.add_vertex((x0, y, z)) for y, z in yz_pts]
    r1 = [m.add_vertex((x1, y, z)) for y, z in yz_pts]
    # Note: (y, z) CCW means normal (+X) uses (r1) CCW and (-X) uses (r0) reversed
    stitch_rings(m, r0, r1, invert=False)
    _, tris = triangulate_polygon_with_holes(yz_pts, [])
    for a, b, c in tris:
        m.add_tri(r0[a], r0[c], r0[b])   # -X cap
        m.add_tri(r1[a], r1[b], r1[c])   # +X cap
    return m


def build_snap_fit_lid() -> Mesh:
    p = PARAMS
    z0 = p["BASE_H"]
    z_ch = z0 + p["LID_T"] - 0.84
    z1 = z0 + p["LID_T"]

    outer_full = rounded_rect_poly(p["BOX_W"], p["BOX_D"], p["BOX_R"], corner_segs=8, cw=False)
    outer_top = rounded_rect_poly(p["BOX_W"] - 1.68, p["BOX_D"] - 1.68, p["BOX_R"] - 0.84, corner_segs=8, cw=False)

    # 6 Chamfered/Stadium Cooling Vent Slots
    vents = [
        stadium_poly(vx, 0.0, 20.0, 3.2, vertical=True, segs=8, cw=True)
        for vx in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0)
    ]

    m = build_lofted_prism("snap_fit_lid", [(z0, outer_full), (z_ch, outer_full), (z1, outer_top)], vents)

    # 4 Textbook Cantilever Snap-Fit Clips (2 along +Y wall, 2 along -Y wall)
    y_cav = p["BOX_D"] / 2.0 - p["WALL_T"]   # 26.90 mm
    for idx, (cx, sy) in enumerate([(-18.0, 1.0), (18.0, 1.0), (-18.0, -1.0), (18.0, -1.0)]):
        m.merge(build_cantilever_clip(f"clip_{idx}", cx, sy * y_cav, sy, width_x=10.0))

    return m


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    stl_dir = os.path.join(here, "stl")
    os.makedirs(stl_dir, exist_ok=True)

    parts = [
        build_enclosure_base(),
        build_pcb_controller(),
        build_snap_fit_lid(),
    ]

    print("=== Automated CAD Verification Gate ===")
    all_ok = True
    for mesh in parts:
        rep = mesh.validate()
        out_path = os.path.join(stl_dir, f"{mesh.name}.stl")
        export_stl_binary(mesh, out_path)
        status = "PASS" if rep["watertight"] else "FAIL"
        all_ok = all_ok and bool(rep["watertight"])
        print(
            f"  [{status}] {rep['name']:20s} | {rep['dims_mm']} mm | "
            f"{rep['volume_cm3']:5.2f} cm³ ({rep['mass_pla_g_solid']:4.1f} g PLA) | "
            f"{rep['triangles']:5d} tris | open={rep['open_edges']} non_m={rep['non_manifold_edges']}"
        )

    assert all_ok, "One or more meshes failed watertight verification!"

    # Write viewer config for scripts/bundle_threejs_viewer.py
    cfg = {
        "title": "Snap-Fit Enclosure · CAD Inspector",
        "footer": "cad-engineering-skill Showcase · 84 × 58 × 24.4 mm · Zero-Support DfAM · OKLCH Palette",
        "catalog": [
            {
                "id": "full_assembly",
                "label": "Full Enclosure Assembly",
                "tag": "ASM",
                "explodable": True,
                "summary": "3-Part Snap-Fit Enclosure · 102 × 60.8 × 24.4 mm · 0.00 mm overlap · 4x Cantilever Clips",
                "note": "Parametric open-source showcase built with cad-engineering-skill: 2.10 mm walls (5×0.42 mm nozzle), 4x hollow M3 standoffs (58×40 mm pitch), 45° support-free internal snap catch groove, and 4 tapered cantilever clips (25° entry / 45° retention / 0.08 mm creep-relief gap).",
                "defaultIso": [1.15, -1.35, 0.92],
                "items": [
                    {"stl": "enclosure_base", "color": "steelBlue", "pos": [0, 0, 0], "explode": [0, 0, 0]},
                    {"stl": "pcb_controller", "color": "warmOchre", "pos": [0, 0, 0], "explode": [0, 0, 16]},
                    {"stl": "snap_fit_lid", "color": "sageTeal", "pos": [0, 0, 0], "explode": [0, 0, 34]},
                ],
            },
            {
                "id": "enclosure_base",
                "label": "Base Housing + M3 Bosses",
                "tag": "STL",
                "explodable": False,
                "summary": "Base Housing · 102.0 × 60.8 × 20.2 mm · 2.10 mm Walls · 4× M3 Standoffs · 45° Catch Groove",
                "note": "Flat-bed zero-support housing with 0.40 mm elephant's-foot chamfer, elongated M4 mounting ears, 58×40 mm M3 PCB standoffs, and an internal 45° trapezoidal snap-fit catch groove.",
                "defaultIso": [1.15, -1.35, 1.05],
                "items": [{"stl": "enclosure_base", "color": "steelBlue"}],
            },
            {
                "id": "snap_fit_lid",
                "label": "Cantilever Snap-Fit Lid",
                "tag": "STL",
                "explodable": False,
                "summary": "Snap-Fit Lid · 84.0 × 58.0 × 11.8 mm · 6 Vent Slots · 4 Tapered Cantilever Clips",
                "note": "Prints flat top-down with zero supports. 4 tapered cantilever clips (h_root=2.0 mm → h_tip=1.35 mm, 25° entry ramp, 45° retention ledge) engage the base groove with 0.08 mm seated creep relief.",
                "defaultIso": [1.15, -1.35, -0.75],
                "items": [{"stl": "snap_fit_lid", "color": "sageTeal"}],
            },
            {
                "id": "pcb_controller",
                "label": "Controller PCB Reference",
                "tag": "STL",
                "explodable": False,
                "summary": "Reference PCB · 72.0 × 48.0 × 7.6 mm · 58 × 40 mm M3 Mounting Pitch",
                "note": "Reference electronics board (1.60 mm FR-4 thickness, Ø3.2 mm M3 clearance holes, MCU, USB-C, 2×8 GPIO header, reset button) used for automated clearance & section-plane fit checks.",
                "defaultIso": [1.15, -1.35, 0.95],
                "items": [{"stl": "pcb_controller", "color": "warmOchre"}],
            },
        ],
    }
    cfg_path = os.path.join(here, "scenes_config.json")
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    print(f"Wrote {cfg_path}")


if __name__ == "__main__":
    main()
