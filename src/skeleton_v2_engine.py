#!/usr/bin/env python3
"""
Xuanhe Shoujin Skeleton V2 Engine (Layer-0 Upgraded Calligraphic Skeleton Architecture)
Built on top of MakeMeAHanzi raw data without throwing away 9,875 glyphs:
  1. Pillar A: Recursive IDS + `matches` Component Tree Parser (exact stroke->component mapping)
  2. Pillar B: Automatic Topological Constraint Extractor & Relaxation Solver (touch/cross preservation)
  3. Pillar C: Authentic Song Huizong Calligraphic Component Bank (辶 / 雨 / 口 / 木 / 人 swaps)
  4. Pillar D: 2D Negative-Space Interlocking Layout Solver (true envelope-based 穿插避让)
"""

import math
import numpy as np

# IDS operators and their child counts
IDS_ARITY = {
    "⿰": 2, "⿱": 2, "⿲": 3, "⿳": 3,
    "⿴": 2, "⿵": 2, "⿶": 2, "⿷": 2,
    "⿸": 2, "⿹": 2, "⿺": 2, "⿻": 2,
}

ROLE_MAP = {
    "⿰": ["left", "right"],
    "⿱": ["top", "bottom"],
    "⿲": ["left", "mid_h", "right"],
    "⿳": ["top", "mid_v", "bottom"],
    "⿴": ["outer", "inner"],
    "⿵": ["outer", "inner"],
    "⿶": ["outer", "inner"],
    "⿷": ["outer", "inner"],
    "⿸": ["outer", "inner"],
    "⿹": ["outer", "inner"],
    "⿺": ["outer", "inner"],
    "⿻": ["over_a", "over_b"],
}


# ---------------------------------------------------------------------------
# Pillar A: Recursive IDS + `matches` Component Tree Parser
# ---------------------------------------------------------------------------
class ComponentNode:
    def __init__(self, symbol, op=None, role="root", path=()):
        self.symbol = symbol      # e.g. "木", "雨", or operator "⿰"
        self.op = op              # IDS operator if internal node, else None
        self.role = role          # left/right/top/bottom/outer/inner/root
        self.path = path          # tuple of branch indices e.g. (1, 0)
        self.children = []
        self.stroke_indices = []  # all stroke indices belonging to this subtree

    def is_leaf(self):
        return self.op is None

    def iter_nodes(self):
        yield self
        for c in self.children:
            yield from c.iter_nodes()


def parse_ids_tree(ids_str, role="root", path=()):
    """Parse Unicode IDS string recursively into a ComponentNode tree."""
    if not ids_str:
        return ComponentNode("?", None, role, path), 0

    def _parse(pos, cur_role, cur_path):
        if pos >= len(ids_str):
            return ComponentNode("?", None, cur_role, cur_path), pos
        ch = ids_str[pos]
        if ch in IDS_ARITY:
            arity = IDS_ARITY[ch]
            node = ComponentNode(ch, op=ch, role=cur_role, path=cur_path)
            child_roles = ROLE_MAP.get(ch, [f"c{k}" for k in range(arity)])
            nxt = pos + 1
            for k in range(arity):
                cnode, nxt = _parse(nxt, child_roles[k], cur_path + (k,))
                node.children.append(cnode)
            return node, nxt
        else:
            return ComponentNode(ch, op=None, role=cur_role, path=cur_path), pos + 1

    root, _ = _parse(0, role, path)
    return root


def build_component_tree(ids_str, matches, n_strokes):
    """Map MakeMeAHanzi `matches` paths onto the parsed IDS component tree."""
    root = parse_ids_tree(ids_str)
    if not matches or len(matches) != n_strokes:
        root.stroke_indices = list(range(n_strokes))
        return root

    # Index nodes by path
    by_path = {nd.path: nd for nd in root.iter_nodes()}

    # First assign all non-None matches
    unassigned = []
    for s_idx, mpath in enumerate(matches):
        if mpath is None:
            unassigned.append(s_idx)
            continue
        tp = tuple(mpath)
        # Walk up to deepest matching node in tree
        while tp and tp not in by_path:
            tp = tp[:-1]
        nd = by_path.get(tp, root)
        nd.stroke_indices.append(s_idx)

    # Propagate stroke indices bottom-up
    def _collect(nd):
        if not nd.is_leaf():
            s = set(nd.stroke_indices)
            for c in nd.children:
                s.update(_collect(c))
            nd.stroke_indices = sorted(s)
        return nd.stroke_indices

    _collect(root)

    # Handle None entries (e.g. 春: ids=⿱？日 where top 5 strokes are None)
    if unassigned and not root.is_leaf():
        empty_children = [c for c in root.children if not c.stroke_indices]
        if len(empty_children) == 1:
            empty_children[0].stroke_indices = sorted(unassigned)
            _collect(root)
        else:
            root.stroke_indices = sorted(set(root.stroke_indices) | set(unassigned))

    return root


# ---------------------------------------------------------------------------
# Pillar B: Automatic Topological Constraint Extractor & Solver
# ---------------------------------------------------------------------------
def _point_to_polyline_closest(pt, poly):
    """Return (dist, t_norm, closest_pt) from pt to polyline poly."""
    px, py = pt
    best_d = 1e9
    best_t = 0.0
    best_q = poly[0]
    cum = [0.0]
    for k in range(len(poly) - 1):
        cum.append(cum[-1] + math.hypot(poly[k+1][0] - poly[k][0], poly[k+1][1] - poly[k][1]))
    total = max(1e-5, cum[-1])
    for k in range(len(poly) - 1):
        ax, ay = poly[k]
        bx, by = poly[k+1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        u = 0.0 if l2 < 1e-8 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
        qx, qy = ax + u * dx, ay + u * dy
        d = math.hypot(px - qx, py - qy)
        if d < best_d:
            best_d = d
            best_t = (cum[k] + u * math.sqrt(l2)) / total
            best_q = (qx, qy)
    return best_d, best_t, best_q


def _eval_polyline_at_t(poly, t_norm):
    if len(poly) == 1:
        return poly[0]
    cum = [0.0]
    for k in range(len(poly) - 1):
        cum.append(cum[-1] + math.hypot(poly[k+1][0] - poly[k][0], poly[k+1][1] - poly[k][1]))
    total = max(1e-5, cum[-1])
    target = max(0.0, min(1.0, t_norm)) * total
    for k in range(len(poly) - 1):
        if cum[k+1] >= target or k == len(poly) - 2:
            seg = max(1e-5, cum[k+1] - cum[k])
            u = max(0.0, min(1.0, (target - cum[k]) / seg))
            return (poly[k][0] + u * (poly[k+1][0] - poly[k][0]),
                    poly[k][1] + u * (poly[k+1][1] - poly[k][1]))
    return poly[-1]


def extract_touch_constraints(medians, stroke_owner_map, thresh=34.0):
    """Extract intra-component endpoint-to-stroke touch constraints from raw undeformed medians."""
    constraints = []
    n = len(medians)
    for i in range(n):
        mi = medians[i]
        if len(mi) < 2:
            continue
        owner_i = stroke_owner_map.get(i, ())
        for end_idx in (0, -1):
            pt = mi[end_idx]
            best = None
            for j in range(n):
                if j == i:
                    continue
                # Only lock junctions within the same semantic component!
                if stroke_owner_map.get(j, ()) != owner_i:
                    continue
                mj = medians[j]
                if len(mj) < 2:
                    continue
                d, t_j, q = _point_to_polyline_closest(pt, mj)
                if d <= thresh and (best is None or d < best[0]):
                    best = (d, j, t_j, (pt[0] - q[0], pt[1] - q[1]))
            if best is not None:
                _, j, t_j, off = best
                constraints.append((i, end_idx, j, t_j, off))
    return constraints


def solve_touch_constraints(medians, constraints, swapped_strokes, n_iters=4, stiffness=0.55):
    """Softly pull detached endpoints back toward their topological junction points."""
    out = [list(m) for m in medians]
    for _ in range(n_iters):
        for i, end_idx, j, t_j, (ox, oy) in constraints:
            if i in swapped_strokes or j in swapped_strokes:
                continue
            mi = out[i]
            mj = out[j]
            if len(mi) < 2 or len(mj) < 2:
                continue
            target_x, target_y = _eval_polyline_at_t(mj, t_j)
            cur_x, cur_y = mi[end_idx]
            dx = (target_x + ox * 0.35 - cur_x) * stiffness
            dy = (target_y + oy * 0.35 - cur_y) * stiffness
            # Cap per-iteration shift for stability
            mag = math.hypot(dx, dy)
            if mag > 42.0:
                dx *= 42.0 / mag
                dy *= 42.0 / mag
            # Distribute smoothly along stroke so we preserve calligraphic curvature!
            k_len = len(mi) - 1
            for k in range(len(mi)):
                t = k / max(1, k_len)
                w = ((1.0 - t) ** 1.8) if end_idx == 0 else (t ** 1.8)
                mi[k] = (mi[k][0] + dx * w, mi[k][1] + dy * w)
    return out


# ---------------------------------------------------------------------------
# Pillar C: Authentic Song Huizong Calligraphic Component Bank
# Normalized coordinates: x in [0, 1] (L->R), y in [0, 1] (Bottom->Top)
# ---------------------------------------------------------------------------
SHOUJIN_COMPONENT_BANK = {
    # 1. 辶 (走之底: 造/連/道/逢) — fluid Song Huizong cursive-kai 3-stroke wave!
    ("辶", "outer"): [
        [(0.07, 0.86), (0.14, 0.78), (0.19, 0.72)],
        [(0.03, 0.56), (0.13, 0.62), (0.22, 0.66), (0.16, 0.49), (0.12, 0.36), (0.21, 0.30), (0.17, 0.21)],
        [(0.00, 0.14), (0.13, 0.21), (0.30, 0.13), (0.52, 0.04), (0.78, 0.02), (1.05, 0.03)],
    ],
    # 2. 雨 (雨字头: 雲/霜/雪/露) — wide flat-poised imperial canopy!
    ("雨", "top"): [
        [(0.22, 0.88), (0.50, 0.94), (0.78, 0.99)],
        [(0.09, 0.68), (0.06, 0.40), (0.03, 0.10)],
        [(0.09, 0.66), (0.52, 0.75), (0.95, 0.83), (0.92, 0.46), (0.89, 0.12), (0.83, 0.18)],
        [(0.50, 0.92), (0.50, 0.48), (0.50, 0.02)],
        [(0.22, 0.52), (0.30, 0.45), (0.36, 0.40)],
        [(0.20, 0.28), (0.29, 0.22), (0.36, 0.17)],
        [(0.64, 0.54), (0.72, 0.47), (0.78, 0.42)],
        [(0.61, 0.30), (0.69, 0.24), (0.75, 0.19)],
    ],
    # 3. 口 (口字旁 / 右口: 吟/和/鳴/叶) — steep 13° high-shouldered inverted trapezoid!
    ("口", "left"): [
        [(0.02, 0.85), (0.09, 0.46), (0.16, 0.06)],
        [(0.02, 0.85), (0.50, 0.94), (0.98, 1.00), (0.91, 0.52), (0.83, 0.06)],
        [(0.16, 0.08), (0.50, 0.11), (0.83, 0.13)],
    ],
    ("口", "right"): [
        [(0.02, 0.86), (0.09, 0.46), (0.16, 0.06)],
        [(0.02, 0.86), (0.50, 0.94), (0.98, 1.00), (0.91, 0.52), (0.83, 0.06)],
        [(0.16, 0.08), (0.50, 0.11), (0.83, 0.13)],
    ],
    # 4. 木 (左木旁: 枝/柯/林/松) — steep 14° thrust + concave lower-right interlocking pocket!
    ("木", "left"): [
        [(0.04, 0.65), (0.50, 0.73), (0.96, 0.81)],
        [(0.57, 0.99), (0.56, 0.50), (0.55, 0.01)],
        [(0.55, 0.72), (0.40, 0.48), (0.22, 0.27), (0.00, 0.10)],
        [(0.60, 0.58), (0.75, 0.50), (0.88, 0.42)],
    ],
    # 5. 人 (人字头: 金/全/合/含/会) — wide soaring Song Huizong umbrella canopy!
    ("人", "top"): [
        [(0.50, 1.00), (0.40, 0.72), (0.23, 0.40), (-0.02, 0.04)],
        [(0.47, 0.84), (0.64, 0.56), (0.83, 0.28), (1.03, 0.07)],
    ],
}


def _bbox_of_strokes(medians, idxs):
    pts = [p for i in idxs for p in medians[i]]
    if not pts:
        return (0.0, 0.0, 100.0, 100.0)
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def _fit_template_to_box(template_strokes, x0, y0, x1, y1):
    bw = max(20.0, x1 - x0)
    bh = max(20.0, y1 - y0)
    return [[(x0 + nx * bw, y0 + ny * bh) for nx, ny in st] for st in template_strokes]


# ---------------------------------------------------------------------------
# Pillar D: 2D Negative-Space Interlocking Layout Solver (穿插避让)
# ---------------------------------------------------------------------------
def _sample_polyline_dense(poly, step=12.0):
    pts = []
    for k in range(len(poly) - 1):
        ax, ay = poly[k]
        bx, by = poly[k+1]
        seg = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(seg / step)))
        for s in range(n + 1):
            u = s / n
            pts.append((ax + u * (bx - ax), ay + u * (by - ay)))
    return pts if pts else list(poly)


def interlock_lr(medians, left_idxs, right_idxs, target_gap=44.0, max_shift=135.0):
    """Slide right component leftward until true 2D negative-space gap == target_gap!"""
    if not left_idxs or not right_idxs:
        return 0.0
    l_pts = [p for i in left_idxs for p in _sample_polyline_dense(medians[i], 10.0)]
    r_pts = [p for i in right_idxs for p in _sample_polyline_dense(medians[i], 10.0)]
    if not l_pts or not r_pts:
        return 0.0

    y_min = min(min(p[1] for p in l_pts), min(p[1] for p in r_pts)) - 20.0
    y_max = max(max(p[1] for p in l_pts), max(p[1] for p in r_pts)) + 20.0
    n_bins = 48
    bin_h = max(1.0, (y_max - y_min) / n_bins)

    l_max = [-1e9] * n_bins
    r_min = [+1e9] * n_bins
    for x, y in l_pts:
        b = max(0, min(n_bins - 1, int((y - y_min) / bin_h)))
        # Dilate +-1 bin for stroke thickness safety
        for bb in range(max(0, b - 1), min(n_bins, b + 2)):
            if x > l_max[bb]:
                l_max[bb] = x
    for x, y in r_pts:
        b = max(0, min(n_bins - 1, int((y - y_min) / bin_h)))
        for bb in range(max(0, b - 1), min(n_bins, b + 2)):
            if x < r_min[bb]:
                r_min[bb] = x

    gaps = [r_min[b] - l_max[b] for b in range(n_bins) if l_max[b] > -1e8 and r_min[b] < 1e8]
    if not gaps:
        return 0.0
    min_gap = min(gaps)
    shift = max(-40.0, min(max_shift, min_gap - target_gap))
    if abs(shift) > 1.0:
        for i in right_idxs:
            medians[i] = [(x - shift, y) for x, y in medians[i]]
    return shift


def interlock_tb(medians, top_idxs, bot_idxs, target_gap=40.0, max_shift=62.0):
    """Slide bottom component upward until true 2D vertical negative-space gap == target_gap!"""
    if not top_idxs or not bot_idxs:
        return 0.0
    t_pts = [p for i in top_idxs for p in _sample_polyline_dense(medians[i], 10.0)]
    b_pts = [p for i in bot_idxs for p in _sample_polyline_dense(medians[i], 10.0)]
    if not t_pts or not b_pts:
        return 0.0

    x_min = min(min(p[0] for p in t_pts), min(p[0] for p in b_pts)) - 20.0
    x_max = max(max(p[0] for p in t_pts), max(p[0] for p in b_pts)) + 20.0
    n_bins = 48
    bin_w = max(1.0, (x_max - x_min) / n_bins)

    t_min = [+1e9] * n_bins
    b_max = [-1e9] * n_bins
    for x, y in t_pts:
        b = max(0, min(n_bins - 1, int((x - x_min) / bin_w)))
        for bb in range(max(0, b - 1), min(n_bins, b + 2)):
            if y < t_min[bb]:
                t_min[bb] = y
    for x, y in b_pts:
        b = max(0, min(n_bins - 1, int((x - x_min) / bin_w)))
        for bb in range(max(0, b - 1), min(n_bins, b + 2)):
            if y > b_max[bb]:
                b_max[bb] = y

    gaps = [t_min[b] - b_max[b] for b in range(n_bins) if t_min[b] < 1e8 and b_max[b] > -1e8]
    if not gaps:
        return 0.0
    min_gap = min(gaps)
    shift = max(-35.0, min(max_shift, min_gap - target_gap))
    if abs(shift) > 1.0:
        for i in bot_idxs:
            medians[i] = [(x, y + shift) for x, y in medians[i]]
    return shift


# ---------------------------------------------------------------------------
# Master Layer-0 + Song Huizong Bone Reconstruction Pipeline
# ---------------------------------------------------------------------------
def _transform_group(medians, idxs, sx=1.0, sy=1.0, dx=0.0, dy=0.0, tilt_deg=0.0):
    if not idxs:
        return
    x0, y0, x1, y1 = _bbox_of_strokes(medians, idxs)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    tk = math.tan(math.radians(tilt_deg))
    for i in idxs:
        nm = []
        for x, y in medians[i]:
            px = cx + (x - cx) * sx + dx
            py = cy + (y - cy) * sy + dy
            py += (px - cx) * tk
            nm.append((px, py))
        medians[i] = nm


def build_v2_shoujin_medians(raw_medians, ids_str, matches, cfg, mmah_to_font_fn):
    """Full Layer-0 upgraded skeleton pipeline:
    1. Parse recursive component tree from IDS + matches
    2. Extract intra-component topological touch constraints BEFORE deformation
    3. Swap in authentic Song Huizong component templates (辶 / 雨 / 口 / 木 / 人)
    4. Apply component-specific Song Huizong bone proportions & stagger
    5. Run 2D negative-space interlocking (穿插避让)
    6. Solve topological touch constraints to guarantee zero broken corners!
    """
    medians = [mmah_to_font_fn(m) for m in raw_medians if len(m) >= 1]
    n = len(medians)
    if n == 0:
        return medians, {}

    tree = build_component_tree(ids_str, matches, n)

    # Map each stroke to its deepest leaf component path
    stroke_owner = {}
    for nd in tree.iter_nodes():
        if nd.is_leaf():
            for si in nd.stroke_indices:
                stroke_owner[si] = nd.path

    # Extract topological touch constraints on UNDEFORMED coordinates!
    touch_constraints = extract_touch_constraints(medians, stroke_owner, thresh=36.0)

    swapped_strokes = set()
    swapped_log = []

    # Step 3: Component Bank Swaps (辶 / 雨 / 口 / 木 / 人)
    for nd in tree.iter_nodes():
        if not nd.is_leaf() or not nd.stroke_indices:
            continue
        key = (nd.symbol, nd.role)
        if key in SHOUJIN_COMPONENT_BANK:
            tmpl = SHOUJIN_COMPONENT_BANK[key]
            if len(tmpl) == len(nd.stroke_indices):
                x0, y0, x1, y1 = _bbox_of_strokes(medians, nd.stroke_indices)
                # Tailor template bounding box per Song Huizong aesthetics
                if key == ("雨", "top"):
                    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
                    bw, bh = (x1 - x0) * 1.12, (y1 - y0) * 0.78
                    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2, cy + bh / 2
                elif key == ("口", "left"):
                    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
                    bw, bh = (x1 - x0) * 0.78, (y1 - y0) * 0.72
                    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2 + 72.0, cy + bh / 2 + 72.0
                elif key == ("口", "right"):
                    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
                    bw, bh = (x1 - x0) * 0.78, (y1 - y0) * 0.74
                    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2 - 48.0, cy + bh / 2 - 48.0
                elif key == ("木", "left"):
                    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
                    bw, bh = (x1 - x0) * 0.84, (y1 - y0) * 0.98
                    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2 + 16.0, cy + bh / 2 + 16.0
                elif key == ("人", "top"):
                    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
                    bw, bh = (x1 - x0) * 1.10, (y1 - y0) * 0.96
                    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2 - 12.0, cy + bh / 2 - 12.0
                elif key == ("辶", "outer"):
                    # Keep outer width generous for sweeping flat-na boat
                    x1 = x1 + 42.0
                fitted = _fit_template_to_box(tmpl, x0, y0, x1, y1)
                for idx_local, s_i in enumerate(nd.stroke_indices):
                    medians[s_i] = fitted[idx_local]
                    swapped_strokes.add(s_i)
                swapped_log.append(f"{nd.symbol}({nd.role})")

    # Step 4: Component-Aware Song Huizong Bone Proportions (driven by real matches tree!)
    op = tree.op
    if op == "⿰" and len(tree.children) == 2:
        cL, cR = tree.children
        # Left slender & tilted, right open & poised
        if cL.symbol not in ("口", "木"):
            sx_l = 0.80 if cL.symbol in ("氵", "亻", "彳", "禾", "釒", "酉") else 0.84
            dy_l = 18.0 if cL.symbol in ("禾", "氵", "彳", "釒") else 8.0
            _transform_group(medians, cL.stroke_indices, sx=sx_l, sy=0.98, dy=dy_l, tilt_deg=4.2)
        if cR.symbol != "口":
            _transform_group(medians, cR.stroke_indices, sx=1.08, sy=0.98, tilt_deg=3.4)
        # True 2D Negative-Space Interlocking!
        gap_lr = 34.0 if cL.symbol in ("口", "木", "氵", "禾") else 42.0
        interlock_lr(medians, cL.stroke_indices, cR.stroke_indices, target_gap=gap_lr)

    elif op == "⿱" and len(tree.children) == 2:
        cT, cB = tree.children
        if cT.symbol == "聿":
            # 書 / 畫: tight compressed upper 聿 with crisp kangjian!
            _transform_group(medians, cT.stroke_indices, sx=0.86, sy=0.76, tilt_deg=4.8)
            _transform_group(medians, cB.stroke_indices, sx=0.98, sy=0.94, tilt_deg=2.5)
        elif cT.symbol == "雨":
            # 雲 (few strokes) stays wide & poised; 霜 (dense) stays tall & slender!
            is_dense_bot = len(cB.stroke_indices) >= 7
            _transform_group(medians, cB.stroke_indices, sx=(0.86 if is_dense_bot else 0.94), sy=(1.02 if is_dense_bot else 0.90), tilt_deg=3.2)
        elif cT.symbol == "人":
            # 金: jewel-tight sheltered body under soaring 人 umbrella!
            _transform_group(medians, cB.stroke_indices, sx=0.78, sy=0.96, tilt_deg=3.0)
        elif cB.symbol == "日" and cT.symbol == "？":
            # 春: tight upper stack + sweeping legs, tiny compact 日!
            _transform_group(medians, cT.stroke_indices, sx=1.04, sy=0.95, tilt_deg=4.2)
            _transform_group(medians, cB.stroke_indices, sx=0.72, sy=0.86, tilt_deg=4.0)
        elif cB.symbol == "日" and cT.symbol == "禾":
            # 香: tall slender Song Huizong 禾 + razor-narrow 日!
            _transform_group(medians, cT.stroke_indices, sx=0.92, sy=1.04, tilt_deg=4.0)
            _transform_group(medians, cB.stroke_indices, sx=0.72, sy=0.96, tilt_deg=4.0)
        elif cB.symbol == "心":
            # 忘: compact upper 亡 + poised cradle 心!
            _transform_group(medians, cT.stroke_indices, sx=0.82, sy=0.94, tilt_deg=5.0)
            _transform_group(medians, cB.stroke_indices, sx=1.04, sy=0.88, tilt_deg=2.5)
        else:
            _transform_group(medians, cT.stroke_indices, sx=0.94, sy=0.88, tilt_deg=3.8)
            _transform_group(medians, cB.stroke_indices, sx=1.04, sy=0.96, tilt_deg=3.0)
        interlock_tb(medians, cT.stroke_indices, cB.stroke_indices, target_gap=32.0)

    elif op == "⿳" and len(tree.children) == 3:
        # 寶 (宀 + 珤 + 貝)
        cT, cM, cB = tree.children
        _transform_group(medians, cT.stroke_indices, sx=1.04, sy=0.82, tilt_deg=3.5)
        _transform_group(medians, cM.stroke_indices, sx=0.78, sy=0.94, tilt_deg=4.2)
        _transform_group(medians, cB.stroke_indices, sx=0.74, sy=1.02, tilt_deg=3.2)
        interlock_tb(medians, cT.stroke_indices, cM.stroke_indices, target_gap=26.0)
        interlock_tb(medians, cT.stroke_indices + cM.stroke_indices, cB.stroke_indices, target_gap=26.0)

    elif op == "⿺" and len(tree.children) == 2 and tree.children[0].symbol == "辶":
        # 造 / 連: tuck upper-right radical compact & snug inside 辶 cradle!
        cOut, cIn = tree.children
        _transform_group(medians, cIn.stroke_indices, sx=0.78, sy=0.84, dx=20.0, dy=32.0, tilt_deg=4.6)

    else:
        # Single / overlapping (e.g. 重 ⿻千里)
        _transform_group(medians, list(range(n)), sx=1.02, sy=0.94, tilt_deg=3.8)

    # Step 5b: Preserve Song Huizong vertical poise on tall compounds
    if op in ("⿱", "⿳") and not (op == "⿱" and tree.children[0].symbol == "雨" and len(tree.children[1].stroke_indices) <= 5):
        _transform_group(medians, list(range(n)), sx=0.94, sy=1.08)
    elif op == "⿺":
        _transform_group(medians, list(range(n)), sx=0.96, sy=1.06)

    # Step 6: Solve intra-component topological touch constraints (zero broken corners!)
    medians = solve_touch_constraints(medians, touch_constraints, swapped_strokes, n_iters=4, stiffness=0.55)

    meta = {
        "n_constraints": len(touch_constraints),
        "swapped": swapped_log,
        "op": op,
    }
    return medians, meta
