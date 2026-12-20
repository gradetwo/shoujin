#!/usr/bin/env python3
"""
Xuanhe Shoujin (宣和瘦金) V3.0 — Authentic Manuscript Brush-Blade Engine (真迹对临晶锋引擎)
Refined directly against Song Huizong's surviving museum manuscripts:
  - 《秾芳诗帖》 (Taipei NPM)
  - 《瑞鹤图》题跋 (Liaoning Provincial Museum)
  - 《楷书千字文》 (Shanghai Museum)

V3.0 Calligraphic Breakthroughs over V2.0:
  1. Taut straight iron-wire horizontals (arch reduced 10.5->3.0, authentic 5.0°-5.5° kangjian)
     with authentic downward-right teardrop ink-press terminal (垂珠斜顿回锋) instead of top-spiked diamonds.
  2. Dedicated `synth_turn_vh` (竖弯钩: 地/也/元/光) & `synth_slant_hook` (斜钩: 飛/我/戈/成)
     for impossibly slender, elastic steel-wire curves and razor-sharp upward hooks.
  3. True Whip-Blade Pie (重切起锋 -> 骤收细刃 -> 甩尾针出) and rich Cut-Knife Na (一波三折切刀平捺).
  4. Adaptive 「因字赋形」 proportions: tall slender silhouettes for 日/月/門/飛/鶴,
     liberated wide wingspan for 天/之/道/一/下.
  5. Authentic 《秾芳诗帖》 Bold 700 contrast: lean iron-wire shafts (15.2) + monumental ink-rich presses (44.5).
"""

import math
import pathops
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen


# ---------------------------------------------------------------------------
# V3.0 Weight Presets (1000 UPM) — Authentic Song Huizong Wire-to-Press Contrast
# ---------------------------------------------------------------------------
WEIGHT_CONFIGS = {
    "Light": {
        "usWeightClass": 300,
        "style_en": "Light",
        "style_zh": "細體",
        "ps_suffix": "Light",
        "macStyle": 0,
        "fsSelection": 0x0040,
        "shaft_r": 12.8,        # V24.0 Unified-skeleton Light 300 (清瘦通透 · 劲而不燥)
        "accent_r": 24.4,       # 1.91x poised Song Huizong chisel contrast
        "min_r": 10.6,
        "aspect_b": 0.56,
        "short_mult": 0.92,     # V24.0 Primary/Secondary hierarchy: quiet secondary strokes
        "dot_r": 23.6,
        "na_belly": 32.5,
        "aspect_x": 0.852,      # LOCKED unified skeleton across all 4 weights!
        "aspect_y": 1.052,
        "target_w": 906.0,
        "target_h": 936.0,
        "kangjian_deg": 6.6,
        "core_pull": 0.175,
        "hero_ext": 1.08,
    },
    "Regular": {
        "usWeightClass": 400,
        "style_en": "Regular",
        "style_zh": "常規",
        "ps_suffix": "Regular",
        "macStyle": 0,
        "fsSelection": 0x0040,
        "shaft_r": 15.0,        # V24.0 Unified-skeleton Regular 400 (骨力完整 · 长篇悦读)
        "accent_r": 28.6,       # 1.91x poised Song Huizong chisel contrast
        "min_r": 12.2,
        "aspect_b": 0.58,
        "short_mult": 0.92,
        "dot_r": 27.8,
        "na_belly": 38.5,
        "aspect_x": 0.852,      # LOCKED unified skeleton across all 4 weights!
        "aspect_y": 1.052,
        "target_w": 906.0,
        "target_h": 936.0,
        "kangjian_deg": 6.6,
        "core_pull": 0.175,
        "hero_ext": 1.08,
    },
    "Medium": {
        "usWeightClass": 500,
        "style_en": "Medium",
        "style_zh": "中等",
        "ps_suffix": "Medium",
        "macStyle": 0,
        "fsSelection": 0x0040,
        "shaft_r": 17.4,        # V24.0 NEW Medium 500 (增强主干 · 屏幕重点与副标题)
        "accent_r": 33.0,       # 1.90x poised Song Huizong chisel contrast
        "min_r": 13.8,
        "aspect_b": 0.59,
        "short_mult": 0.92,
        "dot_r": 32.0,
        "na_belly": 44.0,
        "aspect_x": 0.852,      # LOCKED unified skeleton across all 4 weights!
        "aspect_y": 1.052,
        "target_w": 906.0,
        "target_h": 936.0,
        "kangjian_deg": 6.6,
        "core_pull": 0.175,
        "hero_ext": 1.08,
    },
    "Bold": {
        "usWeightClass": 700,
        "style_en": "Bold",
        "style_zh": "粗體",
        "ps_suffix": "Bold",
        "macStyle": 1,
        "fsSelection": 0x0020,
        "shaft_r": 19.8,        # V24.0 Unified-skeleton Bold 700 (锋芒不钝 · 中宫不塞)
        "accent_r": 37.4,       # 1.89x poised Song Huizong chisel contrast
        "min_r": 15.2,
        "aspect_b": 0.61,
        "short_mult": 0.91,
        "dot_r": 36.0,
        "na_belly": 49.5,
        "aspect_x": 0.852,      # LOCKED unified skeleton across all 4 weights!
        "aspect_y": 1.052,
        "target_w": 906.0,
        "target_h": 936.0,
        "kangjian_deg": 6.6,
        "core_pull": 0.175,
        "hero_ext": 1.08,
    },
    "Text": {
        "usWeightClass": 400,
        "style_en": "Text",
        "style_zh": "正文",
        "ps_suffix": "Text",
        "macStyle": 0,
        "fsSelection": 0x0040,
        "shaft_r": 17.0,        # V25.0 Optical Reading Cut (12px-18px 正文阅读版)
        "accent_r": 27.6,       # 1.62x poised optical contrast (crisp hairlines, zero speckling)
        "min_r": 14.6,          # +20% reinforced hairline floor vs Regular 400
        "aspect_b": 0.62,
        "short_mult": 0.95,
        "dot_r": 27.2,
        "na_belly": 36.5,
        "aspect_x": 0.864,      # Slightly wider calm reading posture
        "aspect_y": 1.042,
        "target_w": 908.0,
        "target_h": 932.0,
        "kangjian_deg": 5.0,    # Gentler line-flow tilt for long paragraphs
        "core_pull": 0.120,     # Open optical counters for 12-16px legibility
        "hero_ext": 1.05,
    },
    "Display": {
        "usWeightClass": 600,
        "style_en": "Display",
        "style_zh": "大字",
        "ps_suffix": "Display",
        "macStyle": 0,
        "fsSelection": 0x0040,
        "is_display": True,
        "shaft_r": 17.6,        # V28.1 Route B (秾芳诗帖大字雄劲风: 瘦劲铁线 + 2.41x 雄厚顿挫)
        "accent_r": 42.5,       # Monumental 2.41x wire-to-press contrast
        "min_r": 13.4,
        "aspect_b": 0.60,
        "short_mult": 0.93,
        "dot_r": 41.0,
        "na_belly": 54.0,
        "aspect_x": 0.878,      # Slightly broader monumental posture for 48px+ display
        "aspect_y": 1.046,
        "target_w": 916.0,
        "target_h": 936.0,
        "kangjian_deg": 7.4,
        "core_pull": 0.195,
        "hero_ext": 1.20,
    },
}

# ---------------------------------------------------------------------------
# Geometry & Bezier Utilities
# ---------------------------------------------------------------------------
def mmah_median_to_font(median):
    pts = []
    for x, y in median:
        fx = x * (1000.0 / 1024.0)
        fy = y * (1000.0 / 1024.0)
        if not pts or math.hypot(fx - pts[-1][0], fy - pts[-1][1]) > 1.5:
            pts.append((fx, fy))
    return pts


def polyline_length(pts):
    if len(pts) < 2:
        return 0.0
    return sum(math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts)-1))


def resample_polyline(pts, n_samples):
    if len(pts) == 0:
        return []
    if len(pts) == 1:
        return [pts[0]] * n_samples
    dists = [0.0]
    for i in range(1, len(pts)):
        dists.append(dists[-1] + math.hypot(pts[i][0] - pts[i-1][0], pts[i][1] - pts[i-1][1]))
    total = dists[-1]
    if total < 1e-4:
        return [pts[0]] * n_samples
    out = []
    j = 0
    for k in range(n_samples):
        target = total * (k / max(1, n_samples - 1))
        while j < len(dists) - 2 and dists[j+1] < target:
            j += 1
        seg = dists[j+1] - dists[j]
        u = 0.0 if seg < 1e-6 else (target - dists[j]) / seg
        out.append((pts[j][0] + u * (pts[j+1][0] - pts[j][0]),
                    pts[j][1] + u * (pts[j+1][1] - pts[j][1])))
    return out


def eval_quad_bezier(p0, p1, p2, n):
    out = []
    for k in range(n):
        t = k / (n - 1)
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def fit_quad_bezier_control(pts):
    p0, p2 = pts[0], pts[-1]
    mid = resample_polyline(pts, 3)[1]
    p1x = 2.0 * mid[0] - 0.5 * (p0[0] + p2[0])
    p1y = 2.0 * mid[1] - 0.5 * (p0[1] + p2[1])
    return (p1x, p1y)


def _rdp_indices(pts, eps=18.0):
    """Ramer-Douglas-Peucker simplification returning original vertex indices."""
    n = len(pts)
    if n <= 2:
        return list(range(n))
    def _rec(a, b):
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        denom = math.hypot(dx, dy)
        max_d, idx = -1.0, -1
        for k in range(a + 1, b):
            px, py = pts[k]
            if denom < 1e-6:
                d = math.hypot(px - ax, py - ay)
            else:
                d = abs(dy * px - dx * py + bx * ay - by * ax) / denom
            if d > max_d:
                max_d, idx = d, k
        if max_d > eps and idx != -1:
            return _rec(a, idx)[:-1] + _rec(idx, b)
        return [a, b]
    return _rec(0, n - 1)


def detect_sharp_corners(pts, angle_thresh_deg=44.0):
    """Detect true calligraphic corners using RDP simplification (catches multi-point bends, ignores jitter)."""
    corners = []
    if len(pts) < 3:
        return corners
    idxs = _rdp_indices(pts, eps=28.0)
    if len(idxs) < 3:
        return corners
    for k in range(1, len(idxs) - 1):
        i_prev, i_cur, i_next = idxs[k - 1], idxs[k], idxs[k + 1]
        v1x, v1y = pts[i_cur][0] - pts[i_prev][0], pts[i_cur][1] - pts[i_prev][1]
        v2x, v2y = pts[i_next][0] - pts[i_cur][0], pts[i_next][1] - pts[i_cur][1]
        l1, l2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
        if l1 < 32.0 or l2 < 32.0:
            continue
        cos_a = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y) / (l1 * l2)))
        turn_deg = math.degrees(math.acos(cos_a))
        if turn_deg >= angle_thresh_deg:
            corners.append((i_cur, turn_deg, (v1x/l1, v1y/l1), (v2x/l2, v2y/l2)))
    return corners


def pathops_union(paths):
    out = pathops.Path()
    try:
        pathops.union(paths, out.getPen())
        return out
    except Exception:
        # Pairwise resilient fallback if Skia pathops hits a degenerate micro-intersection
        acc = paths[0]
        for p in paths[1:]:
            try:
                nxt = pathops.Path()
                pathops.union([acc, p], nxt.getPen())
                acc = nxt
            except Exception:
                # Merge contours without crashing
                nxt = pathops.Path()
                acc.draw(nxt.getPen())
                p.draw(nxt.getPen())
                acc = nxt
        return acc


def polygon_to_path(poly):
    if len(poly) < 3:
        return None
    p = pathops.Path()
    p.moveTo(poly[0][0], poly[0][1])
    for x, y in poly[1:]:
        p.lineTo(x, y)
    p.close()
    try:
        sp = pathops.Path()
        pathops.union([p], sp.getPen())
        return sp
    except Exception:
        return p


# ---------------------------------------------------------------------------
# Fine Calligraphic Stroke Classifier
# ---------------------------------------------------------------------------
def classify_stroke(pts, char_bounds=None):
    if len(pts) < 2:
        return "dot", []

    length = polyline_length(pts)
    dx = pts[-1][0] - pts[0][0]
    dy = pts[-1][1] - pts[0][1]
    ys = [p[1] for p in pts]
    y_span = max(ys) - min(ys)
    angle = math.degrees(math.atan2(dy, dx))
    corners = detect_sharp_corners(pts, angle_thresh_deg=44.0)

    # V8.0: Strip tiny MMAH oblique top-entry jog on descending verticals (可/丁/事/以/长/長/切/元/也)
    # so it never inflates corner count and breaks v_hook, v_ti, or turn_vh!
    if len(corners) >= 2:
        c0_i, c0_turn, c0_d1, c0_d2 = corners[0]
        c0_a1 = math.degrees(math.atan2(c0_d1[1], c0_d1[0]))
        c0_a2 = math.degrees(math.atan2(c0_d2[1], c0_d2[0]))
        if polyline_length(pts[:c0_i + 1]) < 85.0 and c0_turn < 65.0 and (-62.0 <= c0_a1 <= -15.0) and (-108.0 <= c0_a2 <= -72.0):
            corners = corners[1:]

    # V21.0: Protect bottom-row four-dot base (灬: 照/然/無/熱/點/燕/魚) leftmost down-left dot as sculptural dot!
    if len(corners) == 0 and char_bounds is not None and length < 195.0 and (-142.0 <= angle <= -96.0) and dy < 0:
        c_ymin, c_ymax = char_bounds[1], char_bounds[3]
        if max(ys) <= c_ymin + 0.36 * max(1.0, c_ymax - c_ymin):
            return "dot", []

    # 1. Very short strokes
    if length < 135.0 and len(corners) == 0:
        if -10.0 <= angle <= 26.0 and length > 72.0:
            return "short_h", []
        if -108.0 <= angle <= -72.0 and length > 82.0:
            return "short_v", []
        if 15.0 < angle <= 65.0 and length > 68.0:
            return "ti", []
        if -165.0 <= angle <= -108.0 and length > 82.0:
            return "short_pie", []
        return "dot", []

    # 2. Two-corner strokes: 横折钩 (turn_hv_hook), 竖弯钩 (turn_vh_hook), or 走之平捺 (flat_na)
    if len(corners) == 2:
        c0_i, _, c0_d1, c0_d2 = corners[0]
        c1_i, _, c1_d1, c1_d2 = corners[1]
        a0_1 = math.degrees(math.atan2(c0_d1[1], c0_d1[0]))
        a0_2 = math.degrees(math.atan2(c0_d2[1], c0_d2[0]))
        a1_1 = math.degrees(math.atan2(c1_d1[1], c1_d1[0]))
        a1_2 = math.degrees(math.atan2(c1_d2[1], c1_d2[0]))
        hook_seg_len = polyline_length(pts[c1_i:])
        mid_seg = pts[c0_i:c1_i+1]
        mid_dx = abs(pts[c1_i][0] - pts[c0_i][0])
        mid_chord = max(1.0, math.hypot(pts[c1_i][0] - pts[c0_i][0], pts[c1_i][1] - pts[c0_i][1]))
        mid_bend = polyline_length(mid_seg) / mid_chord
        if (-22.0 <= a0_1 <= 28.0) and (-125.0 <= a0_2 <= -60.0) and hook_seg_len < 175.0 and (a1_2 > 112.0 or a1_2 < -145.0) and mid_dx < 135.0 and mid_bend < 1.12:
            return "turn_hv_hook", corners
        # 竖弯钩 (e.g. 也/地/元/光/见): down -> right -> up hook
        if (-120.0 <= a0_1 <= -62.0) and (-28.0 <= a0_2 <= 28.0) and (40.0 <= a1_2 <= 135.0) and hook_seg_len < 190.0:
            return "turn_vh", corners

    if len(corners) >= 2:
        # V9.0: Catch multi-corner curved 竖弯钩 (也/地/元/光/晚/化/见/儿):
        # starts descending vertically -> sweeps right -> ends with crisp upward spear-hook!
        d0x, d0y = pts[min(2, len(pts)-1)][0] - pts[0][0], pts[min(2, len(pts)-1)][1] - pts[0][1]
        a0_start = math.degrees(math.atan2(d0y, d0x))
        last_ci, _, _, last_d2 = corners[-1]
        last_a2 = math.degrees(math.atan2(last_d2[1], last_d2[0]))
        last_hook_len = polyline_length(pts[last_ci:])
        min_y_val = min(ys)
        if (-125.0 <= a0_start <= -52.0) and dx > 105.0 and dy < -30.0 and (pts[-1][1] > min_y_val + 22.0) and (38.0 <= last_a2 <= 140.0) and last_hook_len < 240.0:
            return "turn_vh", corners
        last_dx = pts[-1][0] - pts[corners[-1][0]][0]
        last_dy = pts[-1][1] - pts[corners[-1][0]][1]
        chord2 = max(1.0, math.hypot(dx, dy))
        if (length / chord2) < 1.24 and last_dx > 180.0 and -160.0 <= last_dy <= 40.0 and dx > 200.0:
            return "flat_na", corners
        return "complex", corners

    # 3. Single-corner strokes
    if len(corners) == 1:
        ci, turn_deg, d1, d2 = corners[0]
        a1 = math.degrees(math.atan2(d1[1], d1[0]))
        a2 = math.degrees(math.atan2(d2[1], d2[0]))
        len2 = polyline_length(pts[ci:])

        # V8.0: Authentic 竖钩 & 弯钩 (了/于/子/手/乎/可/丁/事/家/象/水/永)
        if -134.0 <= a1 <= -66.0 and len2 < 185.0 and (a2 > 105.0 or a2 < -145.0):
            return "v_hook", corners
        # V8.0: Dedicated 竖提 (以/长/長/衣/表/民/比/良/食/切/恨) — crisp angular heel + upward-right needle flick!
        if -112.0 <= a1 <= -70.0 and (18.0 <= a2 <= 58.0) and turn_deg >= 102.0:
            return "v_ti", corners
        if -78.0 < a1 <= -14.0 and len2 < 275.0 and a2 > 28.0:
            return "slant_hook", corners
        # V17.0 Dedicated 撇点 (女/好/她/如/始/要/安/母/每/海): down-left pie -> down-right press dot!
        if (-140.0 <= a1 <= -85.0) and (-68.0 <= a2 <= -14.0) and turn_deg >= 42.0 and (pts[-1][1] < pts[ci][1] - 25.0):
            return "pie_dot", corners
        if -25.0 <= a1 <= 30.0 and (-158.0 <= a2 <= -112.0):
            return "turn_h_pie", corners
        if -25.0 <= a1 <= 30.0 and (-112.0 < a2 <= -55.0):
            seg2 = pts[ci:]
            s2_dx = seg2[-1][0] - seg2[0][0]
            s2_dy = seg2[-1][1] - seg2[0][1]
            s2_chord = max(1.0, math.hypot(s2_dx, s2_dy))
            s2_bend = polyline_length(seg2) / s2_chord
            s2_min_y = min(p[1] for p in seg2)
            # If seg2 hooks upward or curves outward right (e.g. Simplified 飞 横斜钩), keep full curved ribbon!
            if (seg2[-1][1] > s2_min_y + 12.0) or s2_bend > 1.12 or s2_dx > 95.0:
                return "complex", corners
            return "turn_hv", corners
        if -120.0 <= a1 <= -62.0 and (-35.0 <= a2 < 18.0):
            return "turn_vh", corners
        last_dx = pts[-1][0] - pts[ci][0]
        last_dy = pts[-1][1] - pts[ci][1]
        chord1 = max(1.0, math.hypot(dx, dy))
        if (length / chord1) < 1.24 and dx > 220.0 and dy < -20.0 and last_dx > 180.0 and -170.0 <= last_dy <= 25.0:
            return "flat_na", corners
        return "complex", corners

    # 4. Smooth (0 sharp corners) strokes
    chord = max(1.0, math.hypot(dx, dy))
    bend_ratio = length / chord

    # Curved 竖弯钩 (地/也/元/光 when smooth curve + upward hook)
    if dy < -90.0 and dx > 110.0 and pts[-1][1] > min(ys) + 28.0:
        d0x, d0y = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        a0 = math.degrees(math.atan2(d0y, d0x))
        if -120.0 <= a0 <= -62.0:
            return "turn_vh", []

    # Geometric guard: if bend_ratio > 1.22, it's a compound bent stroke (e.g. 横折弯钩/乙/九), NEVER a simple straight/na!
    if bend_ratio > 1.22:
        return "complex", []

    # Flat na (走之/之底平捺) BEFORE long_h!
    if dx > 175.0 and (angle < -7.5 or dy < -46.0 or (y_span > 72.0 and dy < -18.0)):
        if angle >= -68.0:
            return ("flat_na" if abs(dy) < dx * 0.52 else "na"), []

    # True horizontal
    if -7.5 <= angle <= 24.0 and dx > 0:
        return ("long_h" if length >= 230.0 else "short_h"), []

    # Rising flick (提)
    if 24.0 < angle <= 68.0 and dx > 0:
        return "ti", []

    # True 竖撇 (月/明/用/周/凡/几): downward stroke curving noticeably left at bottom
    if dy < -260.0 and dx < -85.0 and -115.0 <= angle <= -95.0:
        return "long_pie", []

    # Vertical (check if central suspended needle 悬针 vs crane-leg 垂露)
    if -104.0 <= angle <= -76.0 and dy < 0:
        if len(pts) >= 3:
            end_dx = pts[-1][0] - pts[-2][0]
            end_dy = pts[-1][1] - pts[-2][1]
            if end_dx < -18.0 and end_dy > -10.0:
                return "v_hook", []
        if length >= 250.0:
            if char_bounds is not None:
                cx_s = 0.5 * (pts[0][0] + pts[-1][0])
                if abs(cx_s - 500.0) < 65.0 and pts[-1][1] <= char_bounds[1] + 25.0 and length > 370.0:
                    return "needle_v", []
            return "long_v", []
        return "short_v", []

    # Pie (撇)
    if -170.0 <= angle < -104.0 and dx < 0 and dy < 0:
        return ("long_pie" if length >= 205.0 else "short_pie"), []

    # Diagonal Na (斜捺) vs Long Dot (心/飞/小/六点画): prevent scaled-up dots from becoming giant na!
    if -68.0 <= angle < -7.5 and dx > 0 and dy < 0:
        if length < 175.0 or (angle < -36.0 and (length < 245.0 or dx < 165.0)):
            return "dot", []
        return "na", []

    # Curved slant-hook without sharp corner (飛/我/戈)
    if dy < -155.0 and dx > 50.0 and pts[-1][1] > min(ys) + 14.0:
        return "slant_hook", []

    return "complex", []


# ---------------------------------------------------------------------------
# V11.0 PHYSICAL 42°-ORIENTED ZIHAO (紫毫) ELLIPTICAL BRUSH-ENVELOPE ENGINE
# ---------------------------------------------------------------------------
_BRUSH_ANG = math.radians(-42.0)
_E1X, _E1Y = math.cos(_BRUSH_ANG), math.sin(_BRUSH_ANG)
_E2X, _E2Y = -_E1Y, _E1X


def _make_ellipse_path(cx, cy, a, b, ang=_BRUSH_ANG, n=12):
    ca, sa = math.cos(ang), math.sin(ang)
    p = pathops.Path()
    for i in range(n):
        th = 2.0 * math.pi * i / n
        lx, ly = a * math.cos(th), b * math.sin(th)
        x = cx + lx * ca - ly * sa
        y = cy + lx * sa + ly * ca
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    return p


def _make_chisel_facet(cx, cy, a, b, ang=_BRUSH_ANG):
    """V28.1 Sculpted 8-vertex calligraphic brush-belly facet (外方内圆):
    Crisp oblique leading bevel with smooth organic ink-belly cheeks — eliminates harsh CAD diamond spikes!
    """
    ca, sa = math.cos(ang), math.sin(ang)
    local_pts = [
        (-0.92 * a,  0.04 * b),
        (-0.48 * a,  0.74 * b),
        ( 0.04 * a,  0.96 * b),
        ( 0.56 * a,  0.68 * b),
        ( 0.94 * a,  0.00 * b),
        ( 0.56 * a, -0.68 * b),
        ( 0.04 * a, -0.94 * b),
        (-0.48 * a, -0.70 * b),
    ]
    pts = [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in local_pts]
    return polygon_to_path(pts)


def _sweep_brush_ribbon(samples, radii_a, aspect_b=0.64, cap_start=True, cap_end=True):
    """Exact closed-form mathematical outer envelope of a 42°-oriented elliptical Zihao brush nib."""
    n = len(samples)
    if n < 2:
        return None
    left_pts, right_pts = [], []
    for i in range(n):
        if i == 0:
            tx, ty = samples[1][0] - samples[0][0], samples[1][1] - samples[0][1]
        elif i == n - 1:
            tx, ty = samples[-1][0] - samples[-2][0], samples[-1][1] - samples[-2][1]
        else:
            tx, ty = samples[i+1][0] - samples[i-1][0], samples[i+1][1] - samples[i-1][1]
        tl = math.hypot(tx, ty)
        if tl < 1e-5:
            tx, ty = 1.0, 0.0
        else:
            tx, ty = tx / tl, ty / tl
        nx, ny = -ty, tx

        a = max(0.8, radii_a[i])
        b = a * aspect_b
        ne1 = nx * _E1X + ny * _E1Y
        ne2 = nx * _E2X + ny * _E2Y
        d = math.hypot(a * ne1, b * ne2)
        if d < 1e-5:
            ox, oy = nx * a, ny * a
        else:
            ox = (a * a * ne1 * _E1X + b * b * ne2 * _E2X) / d
            oy = (a * a * ne1 * _E1Y + b * b * ne2 * _E2Y) / d
        left_pts.append((samples[i][0] + ox, samples[i][1] + oy))
        right_pts.append((samples[i][0] - ox, samples[i][1] - oy))

    parts = []
    rp = polygon_to_path(left_pts + list(reversed(right_pts)))
    if rp is not None:
        parts.append(rp)
    if cap_start and radii_a[0] > 3.5:
        parts.append(_make_ellipse_path(samples[0][0], samples[0][1], radii_a[0], radii_a[0] * aspect_b))
    if cap_end and radii_a[-1] > 3.5:
        parts.append(_make_ellipse_path(samples[-1][0], samples[-1][1], radii_a[-1], radii_a[-1] * aspect_b))
    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def _catmull_rom_chain(ctrl_pts, steps_per_seg=6):
    if len(ctrl_pts) < 2:
        return list(ctrl_pts)
    if len(ctrl_pts) == 2:
        return resample_polyline(ctrl_pts, steps_per_seg + 1)
    pts = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[i+1], pts[i+2]
        for k in range(steps_per_seg):
            t = k / steps_per_seg
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2*p1[0]) + (-p0[0] + p2[0])*t + (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0])*t2 + (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0])*t3)
            y = 0.5 * ((2*p1[1]) + (-p0[1] + p2[1])*t + (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1])*t2 + (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1])*t3)
            out.append((x, y))
    out.append(ctrl_pts[-1])
    return out


def synth_horizontal(pts, is_long, cfg, d_scale, alt_seed=0, variant=None):
    """V28.1 Multi-Variant Shoujin Horizontal (5 Context-Selected Configurations):
    - hero_chuizhu:     Single dominant exposed horizontal (一/大/玉底/在顶/書主横) — crisp 42° entry + iron-wire waist + 垂珠回锋顿笔.
    - top_cap_h:        Top exposed capping horizontal (天上/三上/王上/正上/雲上) — graceful arch, crisp chisel entry, poised clean right stop.
    - mid_bridge_h:     Stacked/middle exposed horizontal (三中/王中/连两横/春上中) — ultra-slender iron wire, quiet clean endpoints.
    - enclosed_inner_h: Enclosed horizontal inside boxes (連车内两横/白/月/日/国/東/香) — delicate quiet bar, ZERO drooping press.
    - radical_tilt_h:   Left-radical canted horizontal (木/禾/土/王/扌/钅 in 枝/柯/秾/理/拂) — steep 7.8° upward cant + tucked right stop.
    - short_accent_h:   Short exposed structural horizontal (寸/寺/古/右/拒) — crisp oblique cut + neat clean stop, ZERO drooping blob.
    """
    if variant is None:
        variant = "hero_chuizhu" if is_long else "mid_bridge_h"
    x0, y0 = pts[0]
    x1, y1 = pts[-1]
    dx = max(25.0, x1 - x0)
    length = math.hypot(dx, y1 - y0)
    is_disp = cfg.get("is_display", False)
    is_text = (cfg.get("ps_suffix") == "Text")

    is_hero = (variant == "hero_chuizhu")
    is_top = (variant == "top_cap_h")
    is_inner = (variant == "enclosed_inner_h")
    is_rad = (variant == "radical_tilt_h")
    is_short_acc = (variant == "short_accent_h")

    if is_hero:
        shaft_mult = 1.00
    elif is_top:
        shaft_mult = 0.94
    elif is_inner:
        shaft_mult = 0.84
    elif is_rad:
        shaft_mult = 0.88
    elif is_short_acc:
        shaft_mult = 0.92
    else:  # mid_bridge_h
        shaft_mult = cfg["short_mult"] * 0.94

    shaft = max(cfg["min_r"] * (0.86 if is_inner else 0.96), cfg["shaft_r"] * d_scale * shaft_mult)
    press = max(shaft * (1.78 if is_disp else 1.56), cfg["accent_r"] * d_scale * (1.06 if is_hero else 0.72))
    ab = cfg.get("aspect_b", 0.58)

    var_tilt = (alt_seed % 3 - 1) * 0.22
    cur_deg = math.degrees(math.atan2(y1 - y0, dx))
    if is_rad:
        base_kj = cfg["kangjian_deg"] + 2.8
        target_deg = max(6.2, min(10.5, cur_deg * 0.35 + (base_kj + var_tilt) * 0.65))
    elif is_hero:
        base_kj = cfg["kangjian_deg"] + (1.0 if not is_text else 0.4)
        target_deg = max(3.4, min(8.6, cur_deg * 0.44 + (base_kj + var_tilt) * 0.56))
    elif is_inner:
        base_kj = cfg["kangjian_deg"] * 0.82
        target_deg = max(2.6, min(7.2, cur_deg * 0.50 + base_kj * 0.50))
    else:
        base_kj = cfg["kangjian_deg"] + 0.5
        target_deg = max(3.2, min(8.8, cur_deg * 0.45 + (base_kj + var_tilt) * 0.55))

    ang = math.radians(target_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if is_hero and length > 290.0:
        ext = 28.0 * cfg["hero_ext"]
    elif is_top:
        ext = 8.0
    elif is_inner or is_rad:
        ext = 0.0
    else:
        ext = 3.0
    hL = 0.5 * length + 0.5 * ext
    if is_hero:
        arch = (6.4 if is_disp else 4.8) * min(1.0, length / 240.0)
    elif is_top:
        arch = 3.8 * min(1.0, length / 220.0)
    elif is_inner:
        arch = 1.6 * min(1.0, length / 200.0)
    else:
        arch = 2.6 * min(1.0, length / 200.0)

    def P(u, off_n=0.0):
        s = u * hL
        t = 0.5 * (u + 1.0)
        bow = arch * math.sin(math.pi * t)
        return (mx + s * ca + (bow + off_n) * nx, my + s * sa + (bow + off_n) * ny)

    n = 26 if is_hero else 16
    samples, rads = [], []
    if is_hero:
        waist_min = 0.56 if is_disp else (0.72 if is_text else 0.63)
    elif is_inner:
        waist_min = 0.85
    elif is_rad:
        waist_min = 0.78
    else:
        waist_min = 0.74

    for k in range(n):
        t = k / (n - 1)
        u = 2.0 * t - 1.0
        if is_hero:
            if t < 0.09:
                lt = t / 0.09
                samples.append(P(u, (1.0 - lt) * shaft * 0.34))
                rads.append(shaft * (0.48 + 0.64 * math.sin(math.pi * 0.5 * lt)))
            elif t < 0.80:
                samples.append(P(u, 0.0))
                waist = 1.00 - (1.00 - waist_min) * math.sin(math.pi * ((t - 0.09) / 0.71))
                rads.append(shaft * max(waist_min, waist))
            elif t < 0.89:
                # Authentic Song Huizong upward-right shoulder lift (提锋上挑) before 垂珠 press
                lt = (t - 0.80) / 0.09
                p_end = press * (1.14 if is_disp else 1.02)
                o_up = press * (0.44 if is_disp else 0.36)
                samples.append(P(u, math.sin(math.pi * 0.5 * lt) * o_up))
                rads.append(shaft * 0.82 + (p_end - shaft * 0.82) * (lt ** 1.10))
            else:
                # Authentic Song Huizong 45° downward-right 垂珠 beak press + clean tapered return-tuck!
                lt = (t - 0.89) / 0.11
                p_end = press * (1.14 if is_disp else 1.02)
                drop = 1.24 if is_disp else 1.04
                o_up = 0.44 if is_disp else 0.36
                off_n = press * (o_up - drop * (lt ** 1.08))
                # Sweep slightly further right as it drops, then tuck subtly inward at the very tip
                u_tuck = 1.00 + 0.018 * math.sin(math.pi * lt) - (0.018 if is_disp else 0.014) * (lt ** 2.0)
                samples.append(P(u_tuck, off_n))
                rads.append(p_end * (1.02 - 0.62 * (lt ** 1.25)))
        elif is_inner:
            samples.append(P(u, 0.0))
            if t < 0.12:
                rads.append(shaft * (0.72 + 0.28 * (t / 0.12)))
            elif t < 0.88:
                waist = 1.00 - (1.00 - waist_min) * math.sin(math.pi * ((t - 0.12) / 0.76))
                rads.append(shaft * waist)
            else:
                lt = (t - 0.88) / 0.12
                rads.append(shaft * (0.96 - 0.18 * lt))
        elif is_rad:
            # Left-radical canted bar: crisp entry -> slender -> clean tucked exit (避让)
            samples.append(P(u, 0.0))
            if t < 0.12:
                rads.append(shaft * (0.58 + 0.46 * (t / 0.12)))
            elif t < 0.84:
                waist = 1.00 - (1.00 - waist_min) * math.sin(math.pi * ((t - 0.12) / 0.72))
                rads.append(shaft * waist)
            else:
                lt = (t - 0.84) / 0.16
                rads.append(shaft * (0.96 - 0.24 * lt))
        elif is_top:
            # Top capping horizontal: crisp oblique entry -> elastic arch -> neat poised right cut (no drooping blob!)
            if t < 0.10:
                lt = t / 0.10
                samples.append(P(u, (1.0 - lt) * shaft * 0.26))
                rads.append(shaft * (0.48 + 0.62 * (lt ** 0.72)))
            elif t < 0.86:
                samples.append(P(u, 0.0))
                waist = 1.00 - (1.00 - waist_min) * math.sin(math.pi * ((t - 0.10) / 0.76))
                rads.append(shaft * waist)
            else:
                lt = (t - 0.86) / 0.14
                samples.append(P(u, shaft * 0.14 * (1.0 - lt)))
                rads.append(shaft * (0.96 + 0.28 * math.sin(math.pi * lt * 0.78)))
        else:
            # mid_bridge_h: quiet slender iron-wire waist bar (zero drooping hook!)
            if t < 0.10:
                lt = t / 0.10
                samples.append(P(u, (1.0 - lt) * shaft * 0.18))
                rads.append(shaft * (0.54 + 0.50 * (lt ** 0.78)))
            elif t < 0.86:
                samples.append(P(u, 0.0))
                waist = 1.00 - (1.00 - waist_min) * math.sin(math.pi * ((t - 0.10) / 0.76))
                rads.append(shaft * waist)
            else:
                lt = (t - 0.86) / 0.14
                samples.append(P(u, shaft * 0.08 * (1.0 - lt)))
                rads.append(shaft * (0.94 + 0.16 * math.sin(math.pi * lt * 0.72)))

    rib = _sweep_brush_ribbon(samples, rads, aspect_b=ab * 0.90, cap_start=False, cap_end=(is_inner or is_rad))
    parts = [rib] if rib is not None else []
    if is_hero:
        p_s = _make_chisel_facet(samples[0][0] + 0.08 * shaft, samples[0][1] + 0.12 * shaft, shaft * (1.18 if is_disp else 1.06), shaft * 0.56, ang=math.radians(-40.0))
        p_end_r = press * (1.02 if is_disp else 0.92)
        p_e = _make_chisel_facet(samples[-3][0], samples[-3][1], p_end_r * 0.92, p_end_r * 0.52, ang=math.radians(-46.0))
        for pp in (p_s, p_e):
            if pp is not None: parts.append(pp)
    elif is_inner:
        p_s = _make_chisel_facet(samples[0][0], samples[0][1], shaft * 0.86, shaft * 0.42, ang=math.radians(-38.0))
        if p_s is not None: parts.append(p_s)
    elif is_rad:
        p_s = _make_chisel_facet(samples[0][0] + 0.05 * shaft, samples[0][1] + 0.05 * shaft, shaft * 0.96, shaft * 0.44, ang=math.radians(-38.0))
        if p_s is not None: parts.append(p_s)
    elif is_top:
        p_s = _make_chisel_facet(samples[0][0] + 0.08 * shaft, samples[0][1] + 0.10 * shaft, shaft * (1.14 if is_disp else 1.02), shaft * 0.48, ang=math.radians(-40.0))
        p_e = _make_chisel_facet(samples[-1][0], samples[-1][1], shaft * (1.26 if is_disp else 1.12), shaft * 0.50, ang=math.radians(-44.0))
        for pp in (p_s, p_e):
            if pp is not None: parts.append(pp)
    else:
        p_s = _make_chisel_facet(samples[0][0] + 0.05 * shaft, samples[0][1] + 0.06 * shaft, shaft * (1.02 if is_disp else 0.92), shaft * 0.44, ang=math.radians(-38.0))
        p_e = _make_chisel_facet(samples[-1][0], samples[-1][1], shaft * (1.10 if is_disp else 1.00), shaft * 0.46, ang=math.radians(-42.0))
        for pp in (p_s, p_e):
            if pp is not None: parts.append(pp)
    return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)


def synth_vertical(pts, mode, cfg, d_scale, variant=None):
    """V28.1 Multi-Variant Shoujin Vertical (4 Context-Selected Configurations):
    - needle_v:     悬针竖 (中/申/平/干/十/千/丰/車) — 42° chisel top -> razor 1.0u needle tip.
    - chui_lu_v:    垂露竖 (木/本/东/书/不/下/上) — 42° chisel top -> poised compact teardrop stop.
    - frame_wall_v: 框壁竖 (白/月/日/目/国/回/四/口) — clean slender architectural wall with tidy corner joins.
    - short_v:      短竖 — compact structural vertical.
    """
    if variant is None:
        variant = "needle_v" if mode == "needle_v" else ("short_v" if mode == "short_v" else "chui_lu_v")
    x0, y0 = pts[0]
    x1, y1 = pts[-1]
    dx, dy = x1 - x0, y1 - y0
    L = max(30.0, math.hypot(dx, dy))
    tx, ty = dx / L, dy / L
    rx, ry = -ty, tx
    is_short = (variant == "short_v")
    is_needle = (variant == "needle_v")
    is_wall = (variant == "frame_wall_v")

    shaft_m = cfg["short_mult"] if is_short else (0.96 if is_wall else 1.04)
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * shaft_m)
    press = max(shaft * 1.62, cfg["accent_r"] * d_scale * (0.80 if (is_short or is_wall) else 0.98))
    ab = cfg.get("aspect_b", 0.64)
    ext = (38.0 * cfg["hero_ext"]) if is_needle else 0.0

    n = 20 if not is_short else 13
    samples, rads = [], []
    for k in range(n):
        t = k / (n - 1)
        sway = (5.5 if (not is_short and not is_wall) else (2.4 if is_wall else 1.8)) * math.sin(math.pi * t)
        s = t * (L + ext)
        px = x0 + tx * s + rx * sway
        py = y0 + ty * s + ry * sway
        if t < 0.11:
            lt = t / 0.11
            px += rx * (1.0 - lt) * (-press * (0.20 if is_wall else 0.34))
            py += ry * (1.0 - lt) * (-press * (0.20 if is_wall else 0.34))
            r = press * ((0.52 + 0.56 * math.sin(math.pi * 0.5 * lt)) if is_wall else (0.42 + 0.76 * math.sin(math.pi * 0.5 * lt)))
        elif t < 0.86:
            lt = (t - 0.11) / 0.75
            r = shaft * (1.06 - (0.14 if is_wall else 0.20) * math.sin(math.pi * lt))
            if is_needle and t > 0.72:
                nt = (t - 0.72) / 0.28
                r = max(shaft * 0.20, r * ((1.0 - nt * 0.82) ** 1.15))
        else:
            lt = (t - 0.86) / 0.14
            if is_needle:
                nt = (t - 0.72) / 0.28
                r = max(1.0, shaft * 0.92 * ((1.0 - nt) ** 1.18))
            elif is_short or is_wall:
                r = shaft * (1.10 - 0.18 * lt)
            else:
                px -= rx * lt * press * 0.18
                py -= ry * lt * press * 0.18
                r = shaft * 1.04 + (press * 0.72 - shaft * 1.04) * math.sin(math.pi * lt * 0.7)
        samples.append((px, py))
        rads.append(r)

    rib = _sweep_brush_ribbon(samples, rads, aspect_b=ab, cap_start=False, cap_end=(not is_needle))
    parts = [rib] if rib is not None else []
    p_top = _make_chisel_facet(samples[0][0], samples[0][1], press * (0.68 if (is_short or is_wall) else 0.92), press * (0.38 if (is_short or is_wall) else 0.48), ang=math.radians(-40.0))
    if p_top is not None:
        parts.append(p_top)
    return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)


def synth_turn_hv(pts, corners, has_hook, cfg, d_scale, variant=None):
    """V28.1 Multi-Variant Shoujin Turn-HV (3 Context-Selected Configurations):
    - outer_crane_shoulder: Outer frame turn (白/月/丹/国/回/四/目) — crisp Song Huizong high-lifted 方肩鹤膝.
    - inner_clean_corner:   Compact/inner box turn (春/香/東/造/書/連 inner 日/口/車) — clean sharp slender corner, ZERO oversized bulge!
    - hook_spear_turn:      turn_hv_hook (月/用/周/同/问) — crane shoulder + taut vertical + razor spear hook.
    """
    if variant is None:
        variant = "hook_spear_turn" if has_hook else "outer_crane_shoulder"
    c0 = corners[0][0]
    p0, pc = pts[0], pts[c0]
    if has_hook and len(corners) >= 2:
        p_heel, p_tip = pts[corners[1][0]], pts[-1]
    else:
        p_heel, p_tip = pts[-1], None

    is_inner_corner = (variant == "inner_clean_corner")
    shaft = max(cfg["min_r"] * (0.90 if is_inner_corner else 1.0), cfg["shaft_r"] * d_scale * (0.90 if is_inner_corner else 0.98))
    press = max(shaft * (1.42 if is_inner_corner else 1.70), cfg["accent_r"] * d_scale * (0.82 if is_inner_corner else 1.0))
    ab = cfg.get("aspect_b", 0.64)

    hl = max(20.0, math.hypot(pc[0] - p0[0], pc[1] - p0[1]))
    vl = max(25.0, math.hypot(p_heel[0] - pc[0], p_heel[1] - pc[1]))
    is_disp = cfg.get("is_display", False)
    box_s = max(0.60, min(1.0, min(hl, vl) / 175.0))
    if is_inner_corner:
        kp = press * ((1.04 if is_disp else 0.96) * box_s)
        sh_x = (3.8 if is_disp else 3.0) * box_s
        sh_y = (5.4 if is_disp else 4.2) * box_s
    else:
        kp = press * ((1.32 if is_disp else 1.20) * box_s)
        sh_x = (9.2 if is_disp else 7.4) * box_s
        sh_y = (13.8 if is_disp else 11.0) * box_s

    v_start = (pc[0] + sh_x, pc[1] - 2.0 * box_s)
    h_ctrl = [
        p0,
        (p0[0] + (pc[0] - p0[0]) * 0.5, p0[1] + (pc[1] - p0[1]) * 0.5 + (2.0 if is_inner_corner else 3.2) * box_s),
        (pc[0] + sh_x, pc[1] + sh_y),
        v_start,
    ]
    h_samp = _catmull_rom_chain(h_ctrl, steps_per_seg=5)
    h_rads = []
    for k in range(len(h_samp)):
        t = k / (len(h_samp) - 1)
        if t < 0.12:
            h_rads.append(shaft * (0.44 + 0.58 * (t / 0.12)))
        elif t < 0.72:
            h_rads.append(shaft * (0.98 - 0.20 * math.sin(math.pi * t)))
        elif t < 0.85:
            h_rads.append(shaft * (0.76 if is_inner_corner else 0.70))
        else:
            lt = (t - 0.85) / 0.15
            h_rads.append(shaft * 0.74 + (kp - shaft * 0.74) * (lt ** 1.10))
    p_h = _sweep_brush_ribbon(h_samp, h_rads, aspect_b=ab, cap_start=False, cap_end=True)

    v_mid = (0.5 * (v_start[0] + p_heel[0]) + (1.6 if is_inner_corner else 2.5) * box_s, 0.5 * (v_start[1] + p_heel[1]))
    v_samp = eval_quad_bezier(v_start, v_mid, p_heel, 14)
    v_rads = []
    for k in range(len(v_samp)):
        t = k / (len(v_samp) - 1)
        if t < 0.16:
            lt = t / 0.16
            v_rads.append(kp * (1.0 - lt) + shaft * 1.00 * lt)
        elif t < 0.84:
            v_rads.append(shaft * (1.06 + 0.08 * math.sin(math.pi * t)))
        else:
            lt = (t - 0.84) / 0.16
            v_rads.append(shaft * 1.08 + (press * (0.85 if has_hook else 0.70) - shaft * 1.08) * lt)
    p_shoulder = _make_chisel_facet(v_start[0], v_start[1] + (1.2 if is_inner_corner else 2.0) * box_s, kp * (0.96 if is_inner_corner else 1.06), kp * 0.52, ang=math.radians(-44.0))
    parts = [p_h, p_shoulder, _sweep_brush_ribbon(v_samp, v_rads, aspect_b=ab, cap_start=False, cap_end=True)]

    if has_hook and p_tip is not None:
        hkx, hky = p_tip[0] - p_heel[0], p_tip[1] - p_heel[1]
        hkl = max(18.0, math.hypot(hkx, hky))
        ext = min(36.0, hkl * 0.36) * cfg["hero_ext"]
        tip_e = (p_tip[0] + (hkx / hkl) * ext, p_tip[1] + (hky / hkl) * ext)
        hk_samp = resample_polyline([p_heel, tip_e], 9)
        hk_rads = [max(1.2, press * 0.82 * ((1.0 - k / 8.0) ** 1.35)) for k in range(9)]
        parts.append(_sweep_brush_ribbon(hk_samp, hk_rads, aspect_b=ab * 0.94, cap_start=True, cap_end=False))

    parts = [p for p in parts if p is not None]
    return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)


def synth_pie(pts, is_long, cfg, d_scale, variant=None):
    """V28.1 Multi-Variant Shoujin Pie (4 Context-Selected Configurations):
    - long_whip_pie:  兰叶长撇 (大/太/春/香/家主撇/文/人) — 42° chisel entry -> taut iron-wire -> razor extended whip flick.
    - vertical_pie:   竖撇 (月/用/周/几/风/乃) — stately upright upper 55% -> crisp left sweep at foot.
    - flat_short_pie: 平撇 (千/白/香顶/重/禾/斤) — crisp compact chisel head + short taut razor exit (never over-extended!).
    - nested_pie:     多撇避让 (家/形/影/修内撇) — slenderer shaft & restrained tail so cascading pies breathe cleanly.
    """
    if variant is None:
        variant = "long_whip_pie" if is_long else "flat_short_pie"
    p0, p2 = pts[0], pts[-1]
    p1 = fit_quad_bezier_control(pts)
    L = max(35.0, polyline_length(pts))
    is_disp = cfg.get("is_display", False)

    is_whip = (variant == "long_whip_pie")
    is_vert = (variant == "vertical_pie")
    is_flat = (variant == "flat_short_pie")
    is_nest = (variant == "nested_pie")
    is_dagger = (variant == "straight_dagger_pie")

    if is_nest:
        shaft_m, press_m = 0.84, 0.82
    elif is_dagger:
        shaft_m, press_m = 0.94, 0.96
    elif is_flat:
        shaft_m, press_m = 0.98, 0.90
    elif is_vert:
        shaft_m, press_m = 1.00, 0.98
    else:
        shaft_m, press_m = 0.96, (1.04 if is_disp else 0.98)

    shaft = max(cfg["min_r"] * 0.84, cfg["shaft_r"] * d_scale * shaft_m)
    press = max(shaft * (1.60 if is_disp else 1.48), cfg["accent_r"] * d_scale * press_m)
    ab = cfg.get("aspect_b", 0.56)

    # For vertical_pie (月/用/周/几), keep upper shaft straighter before sweeping left
    if is_vert:
        p1 = (0.76 * p0[0] + 0.24 * p1[0], 0.35 * p0[1] + 0.65 * p1[1])
    elif is_dagger:
        p1 = (0.5 * (p0[0] + p2[0]) + 0.18 * (p1[0] - 0.5 * (p0[0] + p2[0])),
              0.5 * (p0[1] + p2[1]) + 0.18 * (p1[1] - 0.5 * (p0[1] + p2[1])))

    tx, ty = p2[0] - p1[0], p2[1] - p1[1]
    tl = max(1e-4, math.hypot(tx, ty))
    if is_whip:
        ext = min(58.0, L * 0.145) * cfg["hero_ext"]
    elif is_vert:
        ext = min(40.0, L * 0.105) * cfg["hero_ext"]
    elif is_nest:
        ext = min(26.0, L * 0.085) * cfg["hero_ext"]
    elif is_dagger:
        ext = min(22.0, L * 0.095) * cfg["hero_ext"]
    else:  # flat_short_pie
        ext = min(18.0, L * 0.090) * cfg["hero_ext"]

    p2_e = (p2[0] + (tx / tl) * ext, p2[1] + (ty / tl) * ext)
    samp = eval_quad_bezier(p0, p1, p2_e, 22 if (is_whip or is_vert) else 14)
    rads = []
    for k in range(len(samp)):
        t = k / (len(samp) - 1)
        if t < 0.10:
            lt = t / 0.10
            r = press * (0.46 + 0.58 * math.sin(math.pi * 0.5 * lt))
        elif t < 0.28:
            lt = (t - 0.10) / 0.18
            r = press * 1.04 * (1.0 - lt) + shaft * 0.88 * lt
        elif t < 0.68:
            lt = (t - 0.28) / 0.40
            r = shaft * (0.88 - 0.24 * lt)
        else:
            lt = (t - 0.68) / 0.32
            r = max(0.85, shaft * 0.64 * ((1.0 - lt) ** 1.38))
        rads.append(r)
    rib = _sweep_brush_ribbon(samp, rads, aspect_b=ab * 0.92, cap_start=False, cap_end=False)
    p_s = _make_chisel_facet(samp[0][0], samp[0][1], press * (0.86 if is_nest else 0.92), press * 0.45, ang=math.radians(-42.0))
    parts = [pp for pp in (rib, p_s) if pp is not None]
    return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)


def synth_na(pts, is_flat, cfg, d_scale, variant=None):
    """V28.1 Multi-Variant Shoujin Na (4 Context-Selected Configurations):
    - long_na_sweep:    主长捺 (大/太/天/春/金/美/文) — silk entry -> 顺弓 -> knife-belly -> LONG horizontal-right 燕尾出锋.
    - flat_na_boat:     平捺 (造/連/连/道/远/逢) — supple wave-dip -> boat belly -> crisp horizontal-right 燕尾出锋.
    - short_na_retract: 次捺 (逢上捺/叠捺/人字头次捺) — controlled compact knife-belly + restrained flick (0.58x tail).
    - fan_na_dot:       反捺点 (木/禾/米/火左偏旁右点, 如枝/柯/秾/秋, 及不/以反捺) — authentic REVERSE-BOW (反弓) sculptural teardrop!
    """
    if variant is None:
        variant = "flat_na_boat" if is_flat else "long_na_sweep"
    p0, p2 = pts[0], pts[-1]
    p1 = fit_quad_bezier_control(pts)
    is_disp = cfg.get("is_display", False)
    ab = cfg.get("aspect_b", 0.58)

    if variant == "fan_na_dot":
        # Authentic Song Huizong 反捺点 (反弓: upward-convex arch, slender entry, heavy rounded-chisel downward-right press, NO horizontal tail!)
        dx, dy = p2[0] - p0[0], p2[1] - p0[1]
        L = max(32.0, math.hypot(dx, dy))
        ux, uy = dx / L, dy / L
        # Pull right tip slightly inward if overly long in a left radical so it yields cleanly (避让)
        use_L = min(L * 0.96, 210.0)
        p2_t = (p0[0] + ux * use_L, p0[1] + uy * use_L)
        # Reverse-bow (反弓): bulge UP-RIGHT (+perp) instead of sagging down-left!
        nx, ny = -uy, ux
        if ny < 0:
            nx, ny = -nx, -ny
        arch_up = min(22.0, use_L * 0.14)
        ctrl = (0.5 * (p0[0] + p2_t[0]) + nx * arch_up, 0.5 * (p0[1] + p2_t[1]) + ny * arch_up)
        samp = eval_quad_bezier(p0, ctrl, p2_t, 14)
        shaft = max(cfg["min_r"] * 0.78, cfg["shaft_r"] * d_scale * 0.78)
        belly = max(shaft * 1.95, cfg["dot_r"] * d_scale * (1.28 if is_disp else 1.16))
        rads = []
        for k in range(len(samp)):
            t = k / (len(samp) - 1)
            if t < 0.80:
                lt = t / 0.80
                r = shaft * 0.28 + (belly - shaft * 0.28) * (lt ** 1.45)
            else:
                lt = (t - 0.80) / 0.20
                r = belly * (1.00 - 0.22 * lt)
            rads.append(r)
        rib = _sweep_brush_ribbon(samp, rads, aspect_b=min(0.68, ab * 1.05), cap_start=False, cap_end=True)
        p_end = _make_chisel_facet(samp[-1][0], samp[-1][1], belly * 0.88, belly * 0.46, ang=math.radians(-42.0))
        parts = [pp for pp in (rib, p_end) if pp is not None]
        return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)

    if variant == "roof_na_cap":
        # Authentic Song Huizong 人字头盖捺 (金/吟/浴/全/合/含/食/会/余):
        # Poised angled roof diagonal -> crisp triangular shoulder press -> short crisp 24° downward-right release (ZERO flat horizontal blade!)
        dx, dy = p2[0] - p0[0], p2[1] - p0[1]
        L = max(45.0, math.hypot(dx, dy))
        shaft = max(cfg["min_r"] * 0.80, cfg["shaft_r"] * d_scale * 0.84)
        press = max(shaft * (1.72 if is_disp else 1.58), cfg["accent_r"] * d_scale * 0.96)
        p1_r = (0.5 * (p0[0] + p2[0]) + 0.25 * (p1[0] - 0.5 * (p0[0] + p2[0])),
                0.5 * (p0[1] + p2[1]) + 0.25 * (p1[1] - 0.5 * (p0[1] + p2[1])) + 4.0)
        curve = eval_quad_bezier(p0, p1_r, p2, 14)
        ext_r = min(36.0, L * 0.15) * cfg["hero_ext"] * (1.08 if is_disp else 1.0)
        rx_u, ry_u = 0.92, -0.39
        tail = [(p2[0] + rx_u * ext_r * (j / 6.0), p2[1] + ry_u * ext_r * (j / 6.0)) for j in range(1, 7)]
        samp = curve + tail
        belly = press * (1.26 if is_disp else 1.12)
        n_c = len(curve)
        rads = []
        for k in range(len(samp)):
            if k < n_c:
                t = k / (n_c - 1)
                if t < 0.20:
                    r = shaft * (0.24 + 0.50 * (t / 0.20))
                else:
                    lt = (t - 0.20) / 0.80
                    r = shaft * 0.74 + (belly - shaft * 0.74) * (lt ** 1.95)
            else:
                lt = (k - (n_c - 1)) / 6.0
                r = max(1.2, belly * ((1.0 - lt) ** 1.05))
            rads.append(r)
        rib = _sweep_brush_ribbon(samp, rads, aspect_b=min(0.64, ab * 0.98), cap_start=False, cap_end=False)
        p_cut = _make_chisel_facet(curve[-2][0], curve[-2][1], belly * 0.76, belly * 0.38, ang=math.radians(-34.0))
        parts = [pp for pp in (rib, p_cut) if pp is not None]
        return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)

    is_flat_v = (variant == "flat_na_boat")
    is_short_v = (variant == "short_na_retract")
    na_scale = 0.62 if is_short_v else 1.0

    if is_flat_v:
        ml = (0.5 * (p0[0] + p2[0]), 0.5 * (p0[1] + p2[1]))
        p1 = (0.42 * p1[0] + 0.58 * ml[0], 0.42 * p1[1] + 0.58 * ml[1] - 18.0)
    L = max(60.0, polyline_length(pts))
    na_s = 1.0 if is_flat_v else min(1.0, max(0.78, L / 290.0))
    shaft = max(cfg["min_r"] * 0.80, cfg["shaft_r"] * d_scale * (0.80 if is_short_v else 0.86))
    press = max(shaft * (1.72 if is_disp else 1.60), cfg["accent_r"] * d_scale)

    dx_b, dy_b = p2[0] - p0[0], p2[1] - p0[1]
    Lb = max(40.0, math.hypot(dx_b, dy_b))
    pull_back = (24.0 if is_flat_v else 18.0) * na_s
    p_heel = (p2[0] - (dx_b / Lb) * pull_back, p2[1] - (dy_b / Lb) * pull_back)

    # Long, graceful, razor-sharp horizontal-right Song Huizong 燕尾出锋!
    ext = (138.0 if is_flat_v else 124.0) * cfg["hero_ext"] * (1.12 if is_disp else 1.0) * na_s * na_scale
    tip_dy = (6.0 if is_flat_v else -10.0) * na_s * na_scale
    p_tip = (p_heel[0] + ext, p_heel[1] + tip_dy)

    n_c = 18
    curve = eval_quad_bezier(p0, p1, p_heel, n_c)
    dip = 6.5 if is_flat_v else 5.0
    curve = [(cx, cy - dip * math.sin(math.pi * (i / (n_c - 1)))) for i, (cx, cy) in enumerate(curve)]

    belly = press * ((1.22 if is_flat_v else 1.28) if is_disp else (1.06 if is_flat_v else 1.12)) * na_s * (0.86 if is_short_v else 1.0)
    upper_pts = []
    lower_pts = []

    for k in range(n_c):
        t = k / (n_c - 1)
        cx, cy = curve[k]
        if k == 0:
            tx, ty = curve[1][0] - cx, curve[1][1] - cy
        elif k == n_c - 1:
            tx, ty = cx - curve[-2][0], cy - curve[-2][1]
        else:
            tx, ty = curve[k + 1][0] - curve[k - 1][0], curve[k + 1][1] - curve[k - 1][1]
        tl = max(1e-4, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        nx, ny = -ty, tx
        if ny < 0:
            nx, ny = -nx, -ny

        if t < 0.16:
            w_tot = shaft * (0.34 + 0.56 * (t / 0.16))
        else:
            lt = (t - 0.16) / 0.84
            w_tot = shaft * 0.90 + (belly * 1.88 - shaft * 0.90) * (lt ** 2.15)

        upper_pts.append((cx + nx * (w_tot * 0.42), cy + ny * (w_tot * 0.42)))
        lower_pts.append((cx - nx * (w_tot * 0.58), cy - ny * (w_tot * 0.58)))

    u_heel = upper_pts[-1]
    l_heel = lower_pts[-1]
    l_press = (l_heel[0] + belly * 0.30, l_heel[1] - belly * 0.12)
    lower_pts.append(l_press)

    # Concave upper blade (上沿凹弧切锋) from u_heel -> p_tip
    n_t = 14
    u_ctrl = (u_heel[0] + (p_tip[0] - u_heel[0]) * 0.34, u_heel[1] + (p_tip[1] - u_heel[1]) * 0.72)
    for j in range(1, n_t + 1):
        lt = j / n_t
        om = 1.0 - lt
        ux = om * om * u_heel[0] + 2.0 * om * lt * u_ctrl[0] + lt * lt * p_tip[0]
        uy = om * om * u_heel[1] + 2.0 * om * lt * u_ctrl[1] + lt * lt * p_tip[1]
        upper_pts.append((ux, uy))

    # Smooth gently-rising lower edge (下沿平展托锋) from l_press -> p_tip
    l_ctrl = (l_press[0] + (p_tip[0] - l_press[0]) * 0.56, l_press[1] + (p_tip[1] - l_press[1]) * 0.26)
    for j in range(1, n_t):
        lt = j / n_t
        om = 1.0 - lt
        lx = om * om * l_press[0] + 2.0 * om * lt * l_ctrl[0] + lt * lt * p_tip[0]
        ly = om * om * l_press[1] + 2.0 * om * lt * l_ctrl[1] + lt * lt * p_tip[1]
        lower_pts.append((lx, ly))

    poly = upper_pts + list(reversed(lower_pts))
    return polygon_to_path(poly)

def synth_dot(pts, cfg, d_scale, variant=None):
    """V21.0 Sculptural Song Huizong 瓜子点 (curved teardrop jewel belly + crisp 45° angular heel)."""
    p0 = pts[0]
    p1 = pts[-1] if len(pts) >= 2 else (p0[0] + 24.0, p0[1] - 34.0)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 14.0:
        dx, dy, L = 24.0, -36.0, 43.0
    ux, uy = dx / L, dy / L
    dot_m = 0.82 if variant == "compact_echo_dot" else (0.94 if variant == "left_drop_dot" else 1.0)
    press = max(cfg["min_r"] * 1.35, cfg["dot_r"] * d_scale * dot_m)
    ab = cfg.get("aspect_b", 0.64)
    # Compact jewel-like length (eliminates spindly stick look on 灬/氵)
    ext_L = min(L * 1.06, max(L * 0.94, press * 2.55))
    p_end = (p0[0] + ux * ext_L, p0[1] + uy * ext_L)
    # Subtle outward-arching calligraphic curve (外弧内敛)
    if ux >= 0:
        bx, by = -uy, ux
    else:
        bx, by = uy, -ux
    bow = min(13.0, ext_L * 0.13)
    p_ctrl = (p0[0] + ux * ext_L * 0.48 + bx * bow, p0[1] + uy * ext_L * 0.48 + by * bow)
    samp = eval_quad_bezier(p0, p_ctrl, p_end, 12)
    r_max = press * 0.94 * min(1.08, max(0.80, L / 62.0))
    rads = []
    for k in range(12):
        t = k / 11.0
        if t < 0.76:
            rads.append(r_max * (0.12 + 0.88 * ((t / 0.76) ** 1.18)))
        else:
            rads.append(r_max * (1.0 - 0.40 * ((t - 0.76) / 0.24)))
    rib = _sweep_brush_ribbon(samp, rads, aspect_b=ab * 0.88, cap_start=False, cap_end=False)
    chisel_ang = math.radians(-44.0) if ux >= 0 else math.radians(-136.0)
    p_end_c = _make_chisel_facet(samp[-2][0], samp[-2][1], r_max * 0.98, r_max * 0.52, ang=chisel_ang)
    parts = [p for p in (rib, p_end_c) if p is not None]
    return pathops_union(parts) if len(parts) > 1 else (parts[0] if parts else None)


def synth_ti(pts, cfg, d_scale, variant=None):
    """V28.1 Multi-Variant Ti (3 Configurations: water_ice_ti / earth_hand_ti / short_kick_ti)."""
    p0, p1 = pts[0], pts[-1]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = max(28.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    is_water = (variant == "water_ice_ti")
    is_short = (variant == "short_kick_ti")
    press_m = 1.04 if is_water else (0.82 if is_short else 0.90)
    press = max(cfg["min_r"] * 1.32, cfg["accent_r"] * d_scale * press_m)
    ab = cfg.get("aspect_b", 0.64)
    ext = min(32.0 if is_water else (18.0 if is_short else 24.0), L * (0.26 if is_water else 0.18)) * cfg["hero_ext"]
    p_tip = (p1[0] + ux * ext, p1[1] + uy * ext)
    samp = resample_polyline([p0, p_tip], 10)
    exp_p = 1.18 if is_water else (1.42 if is_short else 1.30)
    rads = [max(1.0, press * ((1.0 - k / 9.0) ** exp_p)) for k in range(10)]
    rib = _sweep_brush_ribbon(samp, rads, aspect_b=ab, cap_start=True, cap_end=False)
    if is_water and rib is not None:
        p_s = _make_chisel_facet(p0[0], p0[1], press * 0.92, press * 0.48, ang=math.radians(-42.0))
        if p_s is not None:
            return pathops_union([rib, p_s])
    return rib


def synth_v_hook(pts, corners, cfg, d_scale, variant=None):
    """V16.0 Dedicated crisp 竖钩 / 弯钩 (了/子/于/可/事/小/水/手/家/丁): taut shaft + angular heel + razor hook!"""
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * 1.02)
    press = max(shaft * 1.72, cfg["accent_r"] * d_scale * 0.96)
    ab = cfg.get("aspect_b", 0.61)

    if corners:
        ci = corners[-1][0]
    else:
        # Smooth 0-corner v_hook: split at lowest point (heel)
        ci = min(range(1, len(pts) - 1), key=lambda i: pts[i][1]) if len(pts) >= 3 else len(pts) - 1

    stem = pts[:ci + 1]
    hook = pts[ci:]
    parts = []
    if len(stem) >= 2:
        sl = max(25.0, polyline_length(stem))
        samp = eval_quad_bezier(stem[0], fit_quad_bezier_control(stem), stem[-1], max(12, min(20, int(sl / 22.0) + 8))) if len(stem) >= 3 else resample_polyline(stem, 14)
        rads = []
        ns = len(samp)
        for k in range(ns):
            u = k / (ns - 1)
            if u < 0.12:
                lt = u / 0.12
                r = press * (0.48 + 0.62 * math.sin(math.pi * 0.5 * lt))
            elif u < 0.84:
                lt = (u - 0.12) / 0.72
                r = shaft * (1.10 - 0.22 * math.sin(math.pi * lt))
            else:
                lt = (u - 0.84) / 0.16
                r = shaft * 1.05 + (press * 0.94 - shaft * 1.05) * lt
            rads.append(r)
        p_s = _sweep_brush_ribbon(samp, rads, aspect_b=ab, cap_start=True, cap_end=True)
        if p_s is not None:
            parts.append(p_s)

    if len(hook) >= 2:
        p_heel, p_tip = hook[0], hook[-1]
        hkx, hky = p_tip[0] - p_heel[0], p_tip[1] - p_heel[1]
        hkl = max(16.0, math.hypot(hkx, hky))
        vh_m = 0.72 if variant == "compact_sub_vhook" else (1.08 if variant == "straight_spear_vhook" else 0.96)
        ext = min(30.0 * vh_m, max(12.0, hkl * 0.24 * vh_m)) * cfg["hero_ext"]
        tip_e = (p_tip[0] + (hkx / hkl) * ext, p_tip[1] + (hky / hkl) * ext)
        hk_samp = resample_polyline([p_heel, tip_e], 10)
        hk_rads = [max(1.0, press * 0.92 * ((1.0 - k / 9.0) ** 1.32)) for k in range(10)]
        p_h = _sweep_brush_ribbon(hk_samp, hk_rads, aspect_b=ab * 0.92, cap_start=False, cap_end=False)
        p_heel_c = _make_chisel_facet(p_heel[0], p_heel[1], press * 0.92, press * 0.48, ang=math.radians(-42.0))
        for pp in (p_h, p_heel_c):
            if pp is not None:
                parts.append(pp)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_turn_vh(pts, corners, cfg, d_scale, variant=None):
    """V17.0 Dedicated 竖弯钩 / 浮鹅钩 (也/他/地/她/见/元/光/先/儿): silky elastic bend (ZERO elbow lump) + crisp upward spear hook!"""
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * 0.98)
    press = max(shaft * 1.70, cfg["accent_r"] * d_scale * 0.95)
    ab = cfg.get("aspect_b", 0.61)

    # Locate the right-end upward hook heel (if it hooks up at the end)
    ys = [p[1] for p in pts]
    has_up_hook = (variant != "no_hook_turn_vh") and (pts[-1][1] > min(ys) + 18.0) and (len(pts) >= 3)
    if has_up_hook:
        if corners and corners[-1][0] > len(pts) // 2:
            hi = corners[-1][0]
        else:
            # Find the lowest-rightmost heel point in the second half
            half = max(1, len(pts) // 2)
            hi = min(range(half, len(pts) - 1), key=lambda i: pts[i][1] - 0.15 * pts[i][0])
        body = pts[:hi + 1]
        hook = pts[hi:]
    else:
        body = pts
        hook = []

    parts = []
    if len(body) >= 2:
        bl = max(40.0, polyline_length(body))
        # Smooth continuous Catmull-Rom along the entire L-curve so the bottom-left bend has ZERO ugly lump!
        if len(body) >= 3:
            body_samp = _catmull_rom_chain(body, steps_per_seg=max(3, min(6, int(18 / max(2, len(body) - 1)) + 2)))
        else:
            body_samp = resample_polyline(body, 14)
        rads = []
        nb = len(body_samp)
        for k in range(nb):
            u = k / (nb - 1)
            if u < 0.10:
                lt = u / 0.10
                r = press * (0.46 + 0.56 * math.sin(math.pi * 0.5 * lt))
            elif u < 0.84:
                lt = (u - 0.10) / 0.74
                # Supple slender iron-wire around the bend
                r = shaft * (1.02 - 0.16 * math.sin(math.pi * lt))
            else:
                lt = (u - 0.84) / 0.16
                r = shaft * 0.96 + (press * (0.94 if has_up_hook else 0.68) - shaft * 0.96) * lt
            rads.append(r)
        p_b = _sweep_brush_ribbon(body_samp, rads, aspect_b=ab, cap_start=True, cap_end=True)
        if p_b is not None:
            parts.append(p_b)

    if len(hook) >= 2:
        p_heel, p_tip = hook[0], hook[-1]
        hkx, hky = p_tip[0] - p_heel[0], p_tip[1] - p_heel[1]
        hkl = max(16.0, math.hypot(hkx, hky))
        tvh_m = 1.18 if variant == "wide_swan_vh" else (0.76 if variant == "tight_compact_vh" else 1.0)
        ext = min(30.0 * tvh_m, max(11.0, hkl * 0.22 * tvh_m)) * cfg["hero_ext"]
        # Gentle inward-bowing calligraphic spear hook (eliminates rigid CAD V-kink on 他/晚/也/地!)
        tip_e = (p_tip[0] + (hkx / hkl) * ext - 8.0, p_tip[1] + (hky / hkl) * ext)
        ctrl_hk = (p_heel[0] + (tip_e[0] - p_heel[0]) * 0.55 + 6.0, p_heel[1] + (tip_e[1] - p_heel[1]) * 0.42)
        hk_samp = eval_quad_bezier(p_heel, ctrl_hk, tip_e, 10)
        hk_rads = [max(1.8, press * 0.92 * ((1.0 - k / 9.0) ** 1.25)) for k in range(10)]
        p_h = _sweep_brush_ribbon(hk_samp, hk_rads, aspect_b=ab * 0.90, cap_start=False, cap_end=False)
        p_heel_c = _make_chisel_facet(p_heel[0], p_heel[1], press * 0.90, press * 0.46, ang=math.radians(-38.0))
        for pp in (p_h, p_heel_c):
            if pp is not None:
                parts.append(pp)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_slant_hook(pts, corners, cfg, d_scale, variant=None):
    """V17.0 Dedicated 斜钩 / 卧钩 (我/成/战/戏/或/心/必/思/意/感): elastic steel-bow tension + crisp upward spear hook!"""
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * 1.00)
    press = max(shaft * 1.72, cfg["accent_r"] * d_scale * 0.98)
    ab = cfg.get("aspect_b", 0.61)

    if corners:
        hi = corners[-1][0]
    else:
        hi = min(range(1, len(pts) - 1), key=lambda i: pts[i][1]) if len(pts) >= 3 else len(pts) - 1

    body = pts[:hi + 1]
    hook = pts[hi:]
    parts = []
    if len(body) >= 2:
        bl = max(40.0, polyline_length(body))
        samp = eval_quad_bezier(body[0], fit_quad_bezier_control(body), body[-1], max(14, min(22, int(bl / 24.0) + 8))) if len(body) >= 3 else resample_polyline(body, 14)
        rads = []
        nb = len(samp)
        for k in range(nb):
            u = k / (nb - 1)
            if u < 0.11:
                lt = u / 0.11
                r = press * (0.48 + 0.58 * math.sin(math.pi * 0.5 * lt))
            elif u < 0.85:
                lt = (u - 0.11) / 0.74
                r = shaft * (1.06 - 0.22 * math.sin(math.pi * lt))
            else:
                lt = (u - 0.85) / 0.15
                r = shaft * 1.02 + (press * 0.98 - shaft * 1.02) * lt
            rads.append(r)
        p_b = _sweep_brush_ribbon(samp, rads, aspect_b=ab, cap_start=True, cap_end=True)
        if p_b is not None:
            parts.append(p_b)

    if len(hook) >= 2:
        p_heel, p_tip = hook[0], hook[-1]
        hkx, hky = p_tip[0] - p_heel[0], p_tip[1] - p_heel[1]
        hkl = max(18.0, math.hypot(hkx, hky))
        sl_m = 1.24 if variant == "long_spear_slant" else (0.82 if variant == "compact_slant_hook" else 0.96)
        ext = min(34.0 * sl_m, max(12.0, hkl * 0.24 * sl_m)) * cfg["hero_ext"]
        tip_e = (p_tip[0] + (hkx / hkl) * ext - 6.0, p_tip[1] + (hky / hkl) * ext)
        ctrl_hk = (p_heel[0] + (tip_e[0] - p_heel[0]) * 0.55 + 5.0, p_heel[1] + (tip_e[1] - p_heel[1]) * 0.40)
        hk_samp = eval_quad_bezier(p_heel, ctrl_hk, tip_e, 10)
        hk_rads = [max(1.8, press * 0.94 * ((1.0 - k / 9.0) ** 1.25)) for k in range(10)]
        p_h = _sweep_brush_ribbon(hk_samp, hk_rads, aspect_b=ab * 0.90, cap_start=False, cap_end=False)
        p_heel_c = _make_chisel_facet(p_heel[0], p_heel[1], press * 0.90, press * 0.46, ang=math.radians(-38.0))
        for pp in (p_h, p_heel_c):
            if pp is not None:
                parts.append(pp)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_pie_dot(pts, corners, cfg, d_scale, variant=None):
    """V17.0 Dedicated 撇点 (女/好/她/如/始/要/安/母/每/海): slender pie + clean pivot + rich teardrop press dot!"""
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * 0.96)
    press = max(shaft * 1.68, cfg["accent_r"] * d_scale * 0.94)
    ab = cfg.get("aspect_b", 0.61)

    ci = corners[0][0] if corners else max(1, len(pts) // 2)
    pie_seg = pts[:ci + 1]
    dot_seg = pts[ci:]
    parts = []
    if len(pie_seg) >= 2:
        psamp = eval_quad_bezier(pie_seg[0], fit_quad_bezier_control(pie_seg), pie_seg[-1], 12) if len(pie_seg) >= 3 else resample_polyline(pie_seg, 10)
        prads = []
        np_ = len(psamp)
        for k in range(np_):
            u = k / (np_ - 1)
            if u < 0.16:
                r = press * (0.50 + 0.46 * (u / 0.16))
            elif u < 0.84:
                r = shaft * (1.02 - 0.18 * math.sin(math.pi * ((u - 0.16) / 0.68)))
            else:
                r = shaft * 0.92
            prads.append(r)
        p1 = _sweep_brush_ribbon(psamp, prads, aspect_b=ab, cap_start=True, cap_end=True)
        if p1 is not None:
            parts.append(p1)

    if len(dot_seg) >= 2:
        dsamp = eval_quad_bezier(dot_seg[0], fit_quad_bezier_control(dot_seg), dot_seg[-1], 12) if len(dot_seg) >= 3 else resample_polyline(dot_seg, 10)
        drads = []
        nd = len(dsamp)
        for k in range(nd):
            u = k / (nd - 1)
            if u < 0.78:
                drads.append(shaft * 0.86 + (press * 0.96 - shaft * 0.86) * ((u / 0.78) ** 1.15))
            else:
                drads.append(press * 0.96 * (1.0 - 0.25 * ((u - 0.78) / 0.22)))
        p2 = _sweep_brush_ribbon(dsamp, drads, aspect_b=ab * 0.94, cap_start=True, cap_end=True)
        if p2 is not None:
            parts.append(p2)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_turn_h_pie(pts, corners, cfg, d_scale, variant=None):
    """V22.0 Dedicated 横撇 (又/夕/多/名/各/外/處/水/永): slender iron-wire horizontal + compact 42°竹节折肩 + razor 兰叶撇!"""
    shaft = max(cfg["min_r"] * 0.92, cfg["shaft_r"] * d_scale * 0.96)
    press = max(shaft * 1.56, cfg["accent_r"] * d_scale * 0.92)
    ab = cfg.get("aspect_b", 0.60)

    ci = corners[0][0] if corners else max(1, len(pts) // 3)
    h_seg = pts[:ci + 1]
    p_seg = pts[ci:]
    parts = []

    if len(h_seg) >= 2:
        p0, pc = h_seg[0], h_seg[-1]
        hl = max(20.0, math.hypot(pc[0] - p0[0], pc[1] - p0[1]))
        hs = max(0.65, min(1.0, hl / 150.0))
        kp = press * (0.94 * hs)
        h_mid = (0.5 * (p0[0] + pc[0]), 0.5 * (p0[1] + pc[1]) + 2.0 * hs)
        h_samp = eval_quad_bezier(p0, h_mid, (pc[0] + 3.0 * hs, pc[1] + 4.5 * hs), 11)
        h_rads = []
        for k in range(11):
            t = k / 10.0
            if t < 0.14:
                h_rads.append(shaft * (0.45 + 0.55 * (t / 0.14)))
            elif t < 0.78:
                h_rads.append(shaft * (0.94 - 0.18 * math.sin(math.pi * t)))
            else:
                lt = (t - 0.78) / 0.22
                h_rads.append(shaft * 0.80 + (kp - shaft * 0.80) * lt)
        p_h = _sweep_brush_ribbon(h_samp, h_rads, aspect_b=ab * 0.94, cap_start=False, cap_end=False)
        p_sh = _make_chisel_facet(pc[0] + 2.5 * hs, pc[1] + 2.0 * hs, kp * 0.96, kp * 0.48, ang=math.radians(-42.0))
        for pp in (p_h, p_sh):
            if pp is not None:
                parts.append(pp)

    if len(p_seg) >= 2:
        p0, p2 = p_seg[0], p_seg[-1]
        p1 = fit_quad_bezier_control(p_seg) if len(p_seg) >= 3 else (0.5 * (p0[0] + p2[0]), 0.5 * (p0[1] + p2[1]))
        L = max(35.0, polyline_length(p_seg))
        tx, ty = p2[0] - p1[0], p2[1] - p1[1]
        tl = max(1e-4, math.hypot(tx, ty))
        ext = min(32.0, L * 0.10) * cfg["hero_ext"]
        p2_e = (p2[0] + (tx / tl) * ext, p2[1] + (ty / tl) * ext)
        psamp = eval_quad_bezier(p0, p1, p2_e, 18)
        prads = []
        for k in range(18):
            t = k / 17.0
            if t < 0.16:
                lt = t / 0.16
                r = press * 0.90 * (1.0 - lt) + shaft * 0.94 * lt
            elif t < 0.72:
                lt = (t - 0.16) / 0.56
                r = shaft * (0.94 - 0.26 * lt)
            else:
                lt = (t - 0.72) / 0.28
                r = max(1.8, shaft * 0.68 * ((1.0 - lt) ** 1.18))
            prads.append(r)
        p_p = _sweep_brush_ribbon(psamp, prads, aspect_b=ab * 0.92, cap_start=False, cap_end=False)
        if p_p is not None:
            parts.append(p_p)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_v_ti(pts, corners, cfg, d_scale, variant=None):
    """V22.0 Dedicated 竖提 (以/長/衣/表/民/比/良/食/切/恨): 45° top press + slender vertical + angular chiselled heel + needle flick!"""
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale * 1.00)
    press = max(shaft * 1.66, cfg["accent_r"] * d_scale * 0.96)
    ab = cfg.get("aspect_b", 0.61)

    ci = corners[0][0] if corners else min(range(1, len(pts) - 1), key=lambda i: pts[i][1])
    v_seg = pts[:ci + 1]
    ti_seg = pts[ci:]
    parts = []

    if len(v_seg) >= 2:
        vl = max(25.0, polyline_length(v_seg))
        vsamp = eval_quad_bezier(v_seg[0], fit_quad_bezier_control(v_seg), v_seg[-1], max(12, min(18, int(vl / 24.0) + 7))) if len(v_seg) >= 3 else resample_polyline(v_seg, 12)
        vrads = []
        nv = len(vsamp)
        for k in range(nv):
            u = k / (nv - 1)
            if u < 0.12:
                lt = u / 0.12
                r = press * (0.46 + 0.58 * math.sin(math.pi * 0.5 * lt))
            elif u < 0.85:
                lt = (u - 0.12) / 0.73
                r = shaft * (1.06 - 0.22 * math.sin(math.pi * lt))
            else:
                lt = (u - 0.85) / 0.15
                r = shaft * 0.98 + (press * 0.92 - shaft * 0.98) * lt
            vrads.append(r)
        p_v = _sweep_brush_ribbon(vsamp, vrads, aspect_b=ab, cap_start=False, cap_end=False)
        p_top = _make_chisel_facet(vsamp[0][0], vsamp[0][1], press * 0.90, press * 0.46, ang=math.radians(-40.0))
        p_heel = _make_chisel_facet(vsamp[-1][0], vsamp[-1][1], press * 0.92, press * 0.48, ang=math.radians(-44.0))
        for pp in (p_v, p_top, p_heel):
            if pp is not None:
                parts.append(pp)

    if len(ti_seg) >= 2:
        p0, p1 = ti_seg[0], ti_seg[-1]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        tl = max(18.0, math.hypot(tx, ty))
        ext = min(34.0, max(16.0, tl * 0.28)) * cfg["hero_ext"]
        tip_e = (p1[0] + (tx / tl) * ext, p1[1] + (ty / tl) * ext)
        tsamp = resample_polyline([p0, tip_e], 10)
        trads = [max(1.4, press * 0.88 * ((1.0 - k / 9.0) ** 1.28)) for k in range(10)]
        p_ti = _sweep_brush_ribbon(tsamp, trads, aspect_b=ab * 0.92, cap_start=False, cap_end=False)
        if p_ti is not None:
            parts.append(p_ti)

    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synth_general_brush(pts, stype, corners, cfg, d_scale, variant=None):
    """V22.0 Physical 42° Zihao brush for compound/hooked/curved strokes; dedicated handlers for v_hook/turn_vh/slant_hook/pie_dot/turn_h_pie/v_ti!"""
    if stype == "v_hook":
        return synth_v_hook(pts, corners, cfg, d_scale, variant=variant)
    if stype == "turn_vh":
        return synth_turn_vh(pts, corners, cfg, d_scale, variant=variant)
    if stype == "slant_hook":
        return synth_slant_hook(pts, corners, cfg, d_scale, variant=variant)
    if stype == "pie_dot":
        return synth_pie_dot(pts, corners, cfg, d_scale, variant=variant)
    if stype == "turn_h_pie":
        return synth_turn_h_pie(pts, corners, cfg, d_scale, variant=variant)
    if stype == "v_ti":
        return synth_v_ti(pts, corners, cfg, d_scale, variant=variant)
    c_map = {c[0]: c[1] for c in corners} if corners else {}
    splits = [0] + sorted([ci for ci in c_map.keys() if 0 < ci < len(pts) - 1]) + [len(pts) - 1]
    shaft = max(cfg["min_r"], cfg["shaft_r"] * d_scale)
    press = max(shaft * 1.68, cfg["accent_r"] * d_scale * 0.96)
    ab = cfg.get("aspect_b", 0.61)

    parts = []
    for si in range(len(splits) - 1):
        sub = pts[splits[si]:splits[si+1]+1]
        if len(sub) < 2:
            continue
        sub_len = polyline_length(sub)
        if sub_len < 3.0:
            continue
        is_first = (si == 0)
        is_last = (si == len(splits) - 2)
        start_turn = c_map.get(splits[si], 0.0)
        end_turn = c_map.get(splits[si+1], 0.0)
        sharp_start = (not is_first) and (start_turn >= 58.0)
        sharp_end = (not is_last) and (end_turn >= 58.0)
        is_hook = is_last and (len(splits) >= 3) and (stype in ("v_ti", "slant_hook", "turn_vh", "turn_h_pie") or sub_len < 225.0)
        if is_hook:
            p_h0, p_h1 = sub[0], sub[-1]
            hkx, hky = p_h1[0] - p_h0[0], p_h1[1] - p_h0[1]
            hkl = max(14.0, math.hypot(hkx, hky))
            ext = min(28.0, max(12.0, hkl * 0.22)) * cfg["hero_ext"]
            tip_e = (p_h1[0] + (hkx / hkl) * ext, p_h1[1] + (hky / hkl) * ext)
            # Subtle inward calligraphic curve for smooth spear hooks (風/风/飞/几/九/凡/为/力)
            ctrl_hk = (p_h0[0] + (tip_e[0] - p_h0[0]) * 0.54 + (5.0 if hky > 0 else 0.0),
                       p_h0[1] + (tip_e[1] - p_h0[1]) * 0.42)
            samp = eval_quad_bezier(p_h0, ctrl_hk, tip_e, 10)
        elif len(sub) >= 3:
            samp = eval_quad_bezier(sub[0], fit_quad_bezier_control(sub), sub[-1], max(9, min(18, int(sub_len / 22.0) + 7)))
        else:
            samp = resample_polyline(sub, 9)

        # V16.0: Apply 3-beat crane-knee shoulder lift ONLY on genuine sharp corners (>=58°), NEVER smooth 竖撇 curves!
        if sharp_end and len(samp) >= 5:
            dx_e, dy_e = samp[-1][0] - samp[-2][0], samp[-1][1] - samp[-2][1]
            el = max(1e-4, math.hypot(dx_e, dy_e))
            lift = min(3.8, sub_len * 0.025)
            samp[-2] = (samp[-2][0] - (dy_e / el) * lift, samp[-2][1] + (dx_e / el) * lift)
        rads = []
        n = len(samp)
        for k in range(n):
            u = k / (n - 1)
            r = shaft * (1.04 - 0.22 * math.sin(math.pi * u))
            if is_first and u < 0.15:
                r = press * 0.98 * (1.0 - u / 0.15) + shaft * 1.02 * (u / 0.15)
            if sharp_start and u < 0.18:
                r = press * 0.96 * (1.0 - u / 0.18) + shaft * 0.98 * (u / 0.18)
            if sharp_end and u > 0.72 and u <= 0.85:
                r = shaft * 0.75
            elif sharp_end and u > 0.85:
                lt = (u - 0.85) / 0.15
                r = shaft * 0.75 + (press * 0.96 - shaft * 0.75) * (lt ** 1.05)
            if is_hook:
                r = max(1.0, press * 0.94 * ((1.0 - u) ** 1.30))
            elif is_last and u > 0.62:
                r = max(1.2, shaft * (1.04 - 0.76 * ((u - 0.62) / 0.38)))
            rads.append(r)
        p = _sweep_brush_ribbon(samp, rads, aspect_b=ab, cap_start=True, cap_end=(not is_hook))
        if p is not None:
            parts.append(p)
    if not parts:
        return None
    return pathops_union(parts) if len(parts) > 1 else parts[0]


def synthesize_stroke_path(pts, stype, corners, cfg, d_scale=1.0, alt_seed=0, variant=None):
    if len(pts) < 2:
        return synth_dot(pts, cfg, d_scale)
    if stype == "long_h":
        return synth_horizontal(pts, True, cfg, d_scale, alt_seed, variant=variant)
    elif stype == "short_h":
        return synth_horizontal(pts, False, cfg, d_scale, alt_seed, variant=variant)
    elif stype in ("long_v", "needle_v", "short_v"):
        return synth_vertical(pts, stype, cfg, d_scale, variant=variant)
    elif stype == "turn_hv" and len(corners) >= 1:
        return synth_turn_hv(pts, corners, False, cfg, d_scale, variant=variant)
    elif stype == "turn_hv_hook" and len(corners) >= 2:
        return synth_turn_hv(pts, corners, True, cfg, d_scale, variant=variant)
    elif stype == "long_pie":
        return synth_pie(pts, True, cfg, d_scale, variant=variant)
    elif stype == "short_pie":
        return synth_pie(pts, False, cfg, d_scale, variant=variant)
    elif stype == "na":
        return synth_na(pts, False, cfg, d_scale, variant=variant)
    elif stype == "flat_na":
        return synth_na(pts, True, cfg, d_scale, variant=variant)
    elif stype == "dot":
        return synth_dot(pts, cfg, d_scale, variant=variant)
    elif stype == "ti":
        return synth_ti(pts, cfg, d_scale, variant=variant)
    else:
        return synth_general_brush(pts, stype, corners, cfg, d_scale, variant=variant)


def select_stroke_variants(medians, classified, ids_str, char_bounds):
    """V28.1 Context-Aware Multi-Variant Stroke Selector (一字一策 · 构型择优):
    6 Horizontal / 5 Na / 5 Pie / 4 Turn-HV / 5 Vertical / 3 Dot variants, selected strictly
    when a feature enhances that specific character's calligraphic beauty.
    """
    variants = {}
    min_x, min_y, max_x, max_y = char_bounds
    char_w = max(1.0, max_x - min_x)
    char_h = max(1.0, max_y - min_y)
    n_st = len(medians)
    is_lr = bool(ids_str and ids_str.startswith("⿰"))
    is_zouzhi = bool(ids_str and ids_str.startswith("⿺") and ("辶" in ids_str or "廴" in ids_str))
    has_flat_na = is_zouzhi or any(st == "flat_na" for st, _ in classified)

    # 1. Collect vertical right-walls (from verticals, turn_hv, and complex right-walls) + v_hooks
    v_walls = []
    v_hooks = []
    for idx_w, (mw, (stw, cw)) in enumerate(zip(medians, classified)):
        if stw in ("long_v", "short_v", "needle_v", "v_hook", "v_ti"):
            xs_w = [pt[0] for pt in mw]
            ys_w = [pt[1] for pt in mw]
            if max(ys_w) - min(ys_w) >= 85.0:
                v_walls.append((idx_w, 0.5 * (min(xs_w) + max(xs_w)), min(ys_w), max(ys_w)))
            if stw == "v_hook":
                v_hooks.append((idx_w, mw[0][0], mw[0][1]))
        elif stw in ("turn_hv", "turn_hv_hook") and cw:
            seg_v = mw[cw[0][0]:]
            xs_w = [pt[0] for pt in seg_v]
            ys_w = [pt[1] for pt in seg_v]
            if max(ys_w) - min(ys_w) >= 80.0:
                v_walls.append((idx_w, 0.5 * (min(xs_w) + max(xs_w)), min(ys_w), max(ys_w)))
        elif stw == "complex" and len(mw) >= 3:
            right_i = max(range(len(mw)), key=lambda i: mw[i][0])
            if right_i < len(mw) - 1:
                seg_v = mw[right_i:]
                xs_w = [pt[0] for pt in seg_v]
                ys_w = [pt[1] for pt in seg_v]
                v_span = max(ys_w) - min(ys_w)
                h_span = max(xs_w) - min(xs_w)
                if v_span >= 85.0 and h_span <= v_span * 0.55:
                    v_walls.append((idx_w, 0.5 * (min(xs_w) + max(xs_w)), min(ys_w), max(ys_w)))

    # 2. Horizontals (6 variants)
    hero_candidates = []
    for idx_h, (mh, (sth, _)) in enumerate(zip(medians, classified)):
        if sth not in ("long_h", "short_h"):
            continue
        x0_h, y0_h = mh[0]
        x1_h, y1_h = mh[-1]
        Lh = polyline_length(mh)
        mid_y_h = 0.5 * (y0_h + y1_h)

        if is_lr and x1_h < min_x + 0.50 * char_w and Lh < 0.48 * char_w:
            variants[idx_h] = "radical_tilt_h"
            continue

        enclosed_right = False
        for idx_w, wx, wy0, wy1 in v_walls:
            if idx_w == idx_h:
                continue
            wall_h = wy1 - wy0
            max_gap = 175.0 if wall_h >= 240.0 else 92.0
            if (x1_h - 32.0 <= wx <= x1_h + max_gap) and (wy0 - 28.0 <= y1_h <= wy1 + 28.0):
                enclosed_right = True
                break
        if enclosed_right:
            variants[idx_h] = "enclosed_inner_h"
            continue

        has_hanging_vhook = any(
            (x0_h + 0.35 * Lh <= vhx <= x1_h + 60.0) and (y1_h - 165.0 <= vhy <= y1_h + 65.0)
            for _, vhx, vhy in v_hooks
        )

        if mid_y_h >= max_y - 0.24 * char_h:
            variants[idx_h] = "top_cap_h"
        elif Lh < 0.46 * char_w:
            variants[idx_h] = "short_accent_h"
        else:
            variants[idx_h] = "mid_bridge_h"

        min_frac = 0.44 if n_st <= 5 else 0.56
        if (not has_hanging_vhook) and Lh >= 255.0 and Lh >= min_frac * char_w and x1_h >= max_x - 210.0:
            hero_candidates.append((Lh, mid_y_h, idx_h))

    if hero_candidates and not has_flat_na:
        hero_candidates.sort(key=lambda t: t[0], reverse=True)
        variants[hero_candidates[0][2]] = "hero_chuizhu"

    # 3. Na strokes (5 variants: long_na_sweep / flat_na_boat / roof_na_cap / short_na_retract / fan_na_dot)
    na_list = []
    for idx_n, (mn, (stn, _)) in enumerate(zip(medians, classified)):
        if stn not in ("na", "flat_na"):
            continue
        x0_n, y0_n = mn[0]
        x1_n, y1_n = mn[-1]
        Ln = polyline_length(mn)
        dx_n = x1_n - x0_n
        dy_n = y0_n - y1_n
        strokes_below = sum(1 for j, mj in enumerate(medians) if j != idx_n and max(pt[1] for pt in mj) < y1_n + 85.0 and min(pt[1] for pt in mj) < y1_n - 95.0)

        if is_lr and stn == "na" and x1_n < min_x + 0.52 * char_w:
            variants[idx_n] = "fan_na_dot"
        elif stn == "na" and Ln < 175.0 and dy_n > dx_n * 1.15:
            variants[idx_n] = "fan_na_dot"
        elif stn == "na" and (
            (y1_n > min_y + 0.43 * char_h and strokes_below >= 1) or
            (y1_n > min_y + 0.37 * char_h and strokes_below >= 2 and Ln < 345.0)
        ):
            if y0_n < max_y - 0.22 * char_h and Ln < 280.0:
                variants[idx_n] = "fan_na_dot"
            else:
                variants[idx_n] = "roof_na_cap"
        else:
            na_list.append((idx_n, stn, y1_n, Ln))

    if len(na_list) == 1:
        idx_n, stn, _, _ = na_list[0]
        variants[idx_n] = "flat_na_boat" if stn == "flat_na" else "long_na_sweep"
    elif len(na_list) >= 2:
        primary_idx = min(na_list, key=lambda t: t[2])[0]
        for idx_n, stn, _, _ in na_list:
            if idx_n == primary_idx:
                variants[idx_n] = "flat_na_boat" if stn == "flat_na" else "long_na_sweep"
            else:
                variants[idx_n] = "short_na_retract"

    # 4. Pie strokes (5 variants)
    pie_list = []
    for idx_p, (mp, (stp, _)) in enumerate(zip(medians, classified)):
        if stp not in ("long_pie", "short_pie"):
            continue
        x0_p, y0_p = mp[0]
        x1_p, y1_p = mp[-1]
        Lp = polyline_length(mp)
        dx_p = abs(x0_p - x1_p)
        dy_p = max(1.0, y0_p - y1_p)
        mid_i = max(1, len(mp) // 2)
        up_dx = abs(mp[mid_i][0] - x0_p)
        up_dy = max(1.0, y0_p - mp[mid_i][1])
        if is_lr and x0_p < min_x + 0.44 * char_w and Lp < 360.0 and dy_p > dx_p * 0.95:
            variants[idx_p] = "straight_dagger_pie"
        elif stp == "long_pie" and Lp >= 260.0 and up_dx / up_dy < 0.24 and dy_p > dx_p * 1.45:
            variants[idx_p] = "vertical_pie"
        elif Lp < 225.0 and dy_p < dx_p * 0.72:
            variants[idx_p] = "flat_short_pie"
        else:
            pie_list.append((idx_p, stp, Lp, y1_p))

    if len(pie_list) >= 2:
        best_pie = max(pie_list, key=lambda t: t[2])[0]
        max_lp = max(t[2] for t in pie_list)
        for idx_p, stp, Lp, _ in pie_list:
            if idx_p == best_pie and stp == "long_pie":
                variants[idx_p] = "long_whip_pie"
            elif Lp < 0.86 * max_lp:
                variants[idx_p] = "nested_pie"
            else:
                variants[idx_p] = "long_whip_pie" if stp == "long_pie" else "flat_short_pie"
    elif len(pie_list) == 1:
        idx_p, stp, _, _ = pie_list[0]
        variants[idx_p] = "long_whip_pie" if stp == "long_pie" else "flat_short_pie"

    # 5. Turn-HV (3 active styles)
    for idx_t, (mt, (stt, ct)) in enumerate(zip(medians, classified)):
        if stt == "turn_hv_hook":
            variants[idx_t] = "hook_spear_turn"
        elif stt == "turn_hv" and ct:
            c0 = ct[0][0]
            hl = math.hypot(mt[c0][0] - mt[0][0], mt[c0][1] - mt[0][1])
            vl = math.hypot(mt[-1][0] - mt[c0][0], mt[-1][1] - mt[c0][1])
            if hl >= 0.46 * char_w and vl >= 0.44 * char_h:
                variants[idx_t] = "outer_crane_shoulder"
            else:
                variants[idx_t] = "inner_clean_corner"

    # 6. Verticals (4 styles)
    has_box_turn = any(stt in ("turn_hv", "turn_hv_hook") for stt, _ in classified)
    for idx_v, (mv, (stv, _)) in enumerate(zip(medians, classified)):
        if stv == "needle_v":
            variants[idx_v] = "needle_v"
        elif stv == "short_v":
            variants[idx_v] = "short_v"
        elif stv == "long_v":
            vx = 0.5 * (mv[0][0] + mv[-1][0])
            if has_box_turn and vx < min_x + 0.36 * char_w and not is_lr:
                variants[idx_v] = "frame_wall_v"
            else:
                variants[idx_v] = "chui_lu_v"

    # 7. Dots (3 variants)
    dot_indices = [idx_d for idx_d, (_, (std, _)) in enumerate(zip(medians, classified)) if std == "dot"]
    for idx_d in dot_indices:
        md = medians[idx_d]
        dx_d = md[-1][0] - md[0][0]
        if dx_d < -4.0:
            variants[idx_d] = "left_drop_dot"
        elif len(dot_indices) >= 3 or n_st >= 13:
            variants[idx_d] = "compact_echo_dot"
        else:
            variants[idx_d] = "melon_seed_dot"

    # 8. Remaining Stroke Families (Ti 3 / V-Hook 3 / Turn-VH 3 / Slant-Hook 3 / Pie-Dot 2 / V-Ti 2 / Turn-H-Pie 2)
    for idx_o, (mo, (sto, _)) in enumerate(zip(medians, classified)):
        if idx_o in variants:
            continue
        Lo = polyline_length(mo)
        x0_o, y0_o = mo[0]
        x1_o, y1_o = mo[-1]
        if sto == "ti":
            if is_lr and x1_o < min_x + 0.42 * char_w and (y1_o - y0_o) > (x1_o - x0_o) * 0.75:
                variants[idx_o] = "water_ice_ti"
            elif Lo < 150.0:
                variants[idx_o] = "short_kick_ti"
            else:
                variants[idx_o] = "earth_hand_ti"
        elif sto == "v_hook":
            if Lo < 240.0 or n_st >= 12:
                variants[idx_o] = "compact_sub_vhook"
            elif abs(x1_o - x0_o) < 60.0:
                variants[idx_o] = "straight_spear_vhook"
            else:
                variants[idx_o] = "curved_arch_vhook"
        elif sto == "turn_vh":
            ys_o = [pt[1] for pt in mo]
            if mo[-1][1] <= min(ys_o) + 18.0:
                variants[idx_o] = "no_hook_turn_vh"
            elif (max(pt[0] for pt in mo) - min(pt[0] for pt in mo)) >= 0.48 * char_w:
                variants[idx_o] = "wide_swan_vh"
            else:
                variants[idx_o] = "tight_compact_vh"
        elif sto == "slant_hook":
            dx_o = max(1.0, abs(x1_o - x0_o))
            dy_o = max(1.0, abs(y0_o - min(pt[1] for pt in mo)))
            if dx_o > dy_o * 1.35:
                variants[idx_o] = "heart_bed_hook"
            elif Lo >= 360.0 and x1_o >= max_x - 140.0:
                variants[idx_o] = "long_spear_slant"
            else:
                variants[idx_o] = "compact_slant_hook"
        elif sto == "pie_dot":
            variants[idx_o] = "radical_nv_piedot" if (is_lr and x1_o < min_x + 0.50 * char_w) else "wide_base_piedot"
        elif sto == "v_ti":
            variants[idx_o] = "compact_sub_vti" if (is_lr and x1_o < min_x + 0.48 * char_w) else "sharp_needle_vti"
        elif sto == "turn_h_pie":
            variants[idx_o] = "sweeping_hpie" if Lo >= 320.0 else "compact_hpie"

    return variants


def _reshape_radical_skeletons(medians, ids_str):
    """V28.1 Song Huizong High-Frequency Radical & Component Skeleton Refiner (高频偏旁与构件骨架重塑):
    Applies museum-calibrated geometric posture to the 10 most common Chinese radical structures
    (covering ~5,000+ of 9,875 Hanzi) while preserving stroke connectivity:
      1. ⿰口 (口字旁): compact & perched high (+38u, 0.85x height) — classic 「口在左偏上」
      2. ⿰氵 (三点水): authentic outward-curving crescent arc (middle dot stepped -16u left)
      3. ⿰⺼ (月字旁): razor-slender tall posture (0.78x width, matching real 勝)
      4. ⿰女 (女字旁): slender elevated posture (0.83x width, +16u lift, matching real 嫩)
      5. ⿱艹 (草字头): compact height (0.84x), inward-tilted twin verticals (上开下合), snug tuck
      6. ⿱雨 (雨字头): wider stately canopy (1.12x width, 0.85x height, fixing squeezed 雲/霜/雪/露)
      7. ⿱宀 / ⿱冖 (宝盖/秃宝盖): slightly broader poised canopy (1.06x width, 0.88x height)
      8. 心字底 / 灬四点底: wider low cradle base (1.08x width, 0.86x height, matching real 忘/照)
      9. ⿴囗 / ⿵門 / ⿵门 (全包围/门字框): compact breathing inner core (0.86x) inside stately outer frame
    """
    if not ids_str or len(ids_str) < 2 or len(medians) < 3:
        return medians

    out = [list(m) for m in medians]
    n = len(out)
    op = ids_str[0]
    c1 = ids_str[1]
    c2 = ids_str[2] if len(ids_str) >= 3 else ""

    all_pts = [pt for m in out for pt in m]
    min_x = min(pt[0] for pt in all_pts)
    max_x = max(pt[0] for pt in all_pts)
    min_y = min(pt[1] for pt in all_pts)
    max_y = max(pt[1] for pt in all_pts)
    cx_all = 0.5 * (min_x + max_x)
    cy_all = 0.5 * (min_y + max_y)
    bw_all = max(120.0, max_x - min_x)
    bh_all = max(120.0, max_y - min_y)

    def _transform_strokes(indices, sx=1.0, sy=1.0, dx=0.0, dy=0.0, anchor=None):
        pts_sub = [pt for idx in indices if 0 <= idx < n for pt in out[idx]]
        if not pts_sub:
            return
        if anchor is None:
            ax = 0.5 * (min(pt[0] for pt in pts_sub) + max(pt[0] for pt in pts_sub))
            ay = 0.5 * (min(pt[1] for pt in pts_sub) + max(pt[1] for pt in pts_sub))
        else:
            ax, ay = anchor
        for idx in indices:
            if 0 <= idx < n:
                out[idx] = [(ax + (x - ax) * sx + dx, ay + (y - ay) * sy + dy) for x, y in out[idx]]

    # 1. ⿰口 (口字旁: 吟/鳴/叶/听/唱/叫) -> compact & perched high-left (口在左偏上)!
    if op == "⿰" and c1 == "口" and n >= 5:
        _transform_strokes([0, 1, 2], sx=0.80, sy=0.78, dx=8.0, dy=48.0)

    # 1b. ⿰*口 (右口: 和/如/知/加/扣) -> compact & seated low-right (口在右偏下)!
    if op == "⿰" and c2 == "口" and n >= 5:
        _transform_strokes([n - 3, n - 2, n - 1], sx=0.82, sy=0.80, dx=-8.0, dy=-24.0)

    # 2. ⿰氵 (三点水: 河/清/浴/酒/江/海) -> outward crescent arc + slight lift!
    if op == "⿰" and c1 == "氵" and n >= 5:
        _transform_strokes([0], sx=1.0, sy=1.0, dx=8.0, dy=12.0)
        _transform_strokes([1], sx=1.0, sy=1.0, dx=-20.0, dy=2.0)
        _transform_strokes([2], sx=1.0, sy=1.0, dx=6.0, dy=-6.0)

    # 3. ⿰⺼ / ⿰月 (月字旁: 勝/朋/脚/脸/脑) -> razor-slender tall posture!
    elif op == "⿰" and c1 in ("⺼", "月") and n >= 6:
        _transform_strokes([0, 1, 2, 3], sx=0.76, sy=1.03, dx=10.0, dy=4.0)

    # 4. ⿰女 (女字旁: 嫩/好/她/如/妙) -> slender elevated posture!
    elif op == "⿰" and c1 == "女" and n >= 5:
        _transform_strokes([0, 1, 2], sx=0.80, sy=0.94, dx=8.0, dy=22.0)

    # 4b. ⿰木 / ⿰禾 / ⿰亻 / ⿰彳 (slender left pillars: 枝/柯/和/行/化/作) -> lean & poised high!
    elif op == "⿰" and c1 in ("木", "禾", "亻", "彳") and n >= 5:
        k_left = {"亻": 2, "彳": 3, "木": 4, "禾": 5}[c1]
        if n > k_left + 1:
            _transform_strokes(list(range(k_left)), sx=0.86, sy=0.98, dx=6.0, dy=12.0)

    # 5. ⿱艹 (草字头: 荷/芳/花/草/茶/落) -> compact height + inward-tilted twin verticals (上开下合)!
    elif op == "⿱" and c1 == "艹" and n >= 5:
        _transform_strokes([0, 1, 2], sx=1.06, sy=0.80, dx=0.0, dy=-16.0)
        for s_i, sign in ((1, +1.0), (2, -1.0)):
            ms = out[s_i]
            if len(ms) >= 2:
                y_hi, y_lo = ms[0][1], ms[-1][1]
                sp = max(20.0, y_hi - y_lo)
                out[s_i] = [(x + sign * 15.0 * max(0.0, (y_hi - y) / sp), y) for x, y in ms]

    # 6. ⿱雨 (雨字头: 雲/霜/雪/露/雷) -> wide flat-poised imperial canopy + compact base!
    elif op == "⿱" and c1 == "雨" and n >= 10:
        _transform_strokes(list(range(8)), sx=1.18, sy=0.74, dx=0.0, dy=-22.0)
        _transform_strokes(list(range(8, n)), sx=0.94, sy=0.88, dx=0.0, dy=16.0)

    # 7. ⿱宀 / ⿱冖 (宝盖/秃宝盖: 家/字/寶/官/守/冠) -> wide poised canopy + tighter sheltered body!
    elif op == "⿱" and c1 in ("宀", "冖") and n >= 5:
        k_cnt = 3 if c1 == "宀" else 2
        _transform_strokes(list(range(k_cnt)), sx=1.12, sy=0.82, dx=0.0, dy=-12.0)
        _transform_strokes(list(range(k_cnt, n)), sx=0.90, sy=0.96, dx=0.0, dy=4.0)

    # 7b. ⿱人 / ⿱八 / ⿱𠆢 (人字头/八字头: 金/全/合/含/会/余/公/分/今) -> wide umbrella canopy + jewel-tight inner core!
    elif op == "⿱" and c1 in ("人", "八", "𠆢") and n >= 4:
        _transform_strokes([0, 1], sx=1.12, sy=0.95, dx=0.0, dy=-8.0)
        _transform_strokes(list(range(2, n)), sx=0.80, sy=0.95, dx=0.0, dy=8.0)

    # 8. 心字底 / 灬四点底 (忘/思/意/感/忠/照/然/熱) -> wide flat sweeping cradle + compact top!
    if op == "⿱" and c2 in ("心", "灬") and n >= 6:
        _transform_strokes(list(range(0, n - 4)), sx=0.86, sy=0.94, dx=0.0, dy=-8.0)
        _transform_strokes([n - 4, n - 3, n - 2, n - 1], sx=1.08, sy=0.84, dx=0.0, dy=10.0)

    # 9. ⿴囗 / ⿵門 / ⿵门 (全包围/门字框: 国/回/园/图/问/间) -> compact breathing inner core!
    if op == "⿴" and c1 == "囗" and n >= 5:
        # In MakeMeAHanzi, 囗 is stroke 0 (left v), stroke 1 (top-right turn), and LAST stroke (bottom closing h)
        inner_idxs = list(range(2, n - 1))
        _transform_strokes(inner_idxs, sx=0.88, sy=0.88, dx=0.0, dy=0.0)
    elif op == "⿵" and c1 in ("门", "門") and n >= 5:
        k_gate = 3 if c1 == "门" else 8
        if n > k_gate:
            _transform_strokes(list(range(k_gate, n)), sx=0.88, sy=0.88, dx=0.0, dy=-6.0)

    return out


def _taper_box_components(medians):
    """V28.1 Authentic Song Huizong 口 / 日 / 曰 / 田 Sub-Component Skeleton Refinement:
    Detects closed rectangular sub-components (left vertical + top-right turn + bottom closing bar)
    and applies Song Huizong's signature inverted-trapezoid inward taper (上宽下窄倒梯形)
    while keeping all 4 corners and inner horizontals 100% sealed!
    """
    n = len(medians)
    if n < 3:
        return medians
    used_left = set()
    used_turn = set()
    boxes = []
    for i in range(n):
        m_v = medians[i]
        if len(m_v) < 2:
            continue
        vx0, vy0 = m_v[0]
        vx1, vy1 = m_v[-1]
        v_h = vy0 - vy1
        v_dx = abs(vx1 - vx0)
        if not (75.0 <= v_h <= 560.0 and v_dx <= max(45.0, v_h * 0.24)):
            continue
        for j in range(i + 1, min(n, i + 4)):
            if j in used_turn:
                continue
            m_t = medians[j]
            if len(m_t) < 3:
                continue
            tx0, ty0 = m_t[0]
            tx1, ty1 = m_t[-1]
            if math.hypot(tx0 - vx0, ty0 - vy0) > 75.0:
                continue
            c_idx = max(range(len(m_t)), key=lambda k: m_t[k][0] + 0.35 * m_t[k][1])
            if c_idx == 0 or c_idx == len(m_t) - 1:
                continue
            cx_t, cy_t = m_t[c_idx]
            box_w = cx_t - vx0
            right_h = cy_t - ty1
            if not (85.0 <= box_w <= 560.0 and right_h >= v_h * 0.68 and abs(ty1 - vy1) <= 95.0):
                continue
            bot_idx = None
            inner_hs = []
            for k in range(j + 1, min(n, j + 7)):
                m_h = medians[k]
                if len(m_h) < 2:
                    continue
                hx0, hy0 = m_h[0]
                hx1, hy1 = m_h[-1]
                h_len = hx1 - hx0
                if h_len >= box_w * 0.55 and abs(hy1 - hy0) <= max(45.0, h_len * 0.35):
                    if (vx0 - 65.0 <= hx0 <= vx0 + box_w * 0.35) and (cx_t - box_w * 0.35 <= hx1 <= cx_t + 65.0):
                        mid_hy = 0.5 * (hy0 + hy1)
                        if abs(mid_hy - 0.5 * (vy1 + ty1)) <= 65.0:
                            bot_idx = k
                        elif min(vy1, ty1) + 25.0 < mid_hy < max(vy0, cy_t) - 25.0:
                            inner_hs.append(k)
            if bot_idx is not None:
                boxes.append((i, j, c_idx, bot_idx, inner_hs, box_w, v_h))
                used_left.add(i)
                used_turn.add(j)
                break

    if not boxes:
        return medians

    out = [list(m) for m in medians]
    for i_v, i_t, c_idx, i_b, inner_hs, box_w, box_h in boxes:
        if box_w > 460.0 and box_h > 460.0:
            continue
        is_kou = (len(inner_hs) == 0 and box_h <= 290.0)
        taper_frac = 0.115 if is_kou else 0.078
        dx_in = min(40.0, box_w * taper_frac)
        # Song Huizong High Proud Shoulder (高耸肩角): top bar climbs steeply up-right (+7-9% of box_w)
        dy_shoulder = min(24.0, box_w * (0.095 if is_kou else 0.082))
        y_top = 0.5 * (out[i_v][0][1] + out[i_t][c_idx][1])
        y_bot = 0.5 * (out[i_v][-1][1] + out[i_t][-1][1])
        span_y = max(30.0, y_top - y_bot)
        tx0_top = out[i_t][0][0]
        tx_c_top = out[i_t][c_idx][0]
        top_span = max(15.0, tx_c_top - tx0_top)

        new_v = []
        for x, y in out[i_v]:
            f = max(0.0, min(1.0, (y_top - y) / span_y))
            ny = (y_top - (y_top - y) * (0.89 if is_kou else 1.0)) - dy_shoulder * 0.25 * (1.0 - f)
            new_v.append((x + dx_in * f, ny))
        out[i_v] = new_v

        new_t = []
        for idx_p, (x, y) in enumerate(out[i_t]):
            if idx_p <= c_idx:
                u = max(0.0, min(1.0, (x - tx0_top) / top_span))
                # Left end drops slightly (-0.25), right shoulder lifts proudly (+0.75) -> crisp upward slash!
                ny = y + dy_shoulder * (u - 0.25)
                new_t.append((x, ny))
            else:
                f = max(0.0, min(1.0, (y_top - y) / span_y))
                ny = (y_top - (y_top - y) * (0.89 if is_kou else 1.0)) + dy_shoulder * 0.75 * (1.0 - f)
                new_t.append((x - dx_in * 1.18 * f, ny))
        out[i_t] = new_t

        new_b = []
        m_b = out[i_b]
        bx0, bx1 = m_b[0][0], m_b[-1][0]
        bspan = max(10.0, bx1 - bx0)
        for x, y in m_b:
            u = max(0.0, min(1.0, (x - bx0) / bspan))
            shift_x = dx_in * (1.0 - u) - dx_in * 1.18 * u
            ny = (y_top - (y_top - y) * (0.89 if is_kou else 1.0)) + dy_shoulder * 0.35 * (u - 0.35)
            new_b.append((x + shift_x, ny))
        out[i_b] = new_b

        for ih in inner_hs:
            m_ih = out[ih]
            ix0, ix1 = m_ih[0][0], m_ih[-1][0]
            ispan = max(10.0, ix1 - ix0)
            new_ih = []
            for x, y in m_ih:
                f = max(0.0, min(1.0, (y_top - y) / span_y))
                u = max(0.0, min(1.0, (x - ix0) / ispan))
                shift_x = (dx_in * f) * (1.0 - u) - (dx_in * 1.18 * f) * u
                ny = y + dy_shoulder * 0.45 * (u - 0.35)
                new_ih.append((x + shift_x, ny))
            out[ih] = new_ih

    return out


# ---------------------------------------------------------------------------
# V28.1 Manuscript-Calibrated Skeleton Reshaping (真迹骨架比例重构)
# Calibrated directly from 88 Song Huizong museum glyphs (manuscript_style_profile.json):
#   - box (白/月/丹/日/目): preserve slender vertical poise (AR ~0.66) + top-wide trapezoid (taper ~0.86)
#   - zouzhi (辶/廴: 連/连/造/道/逢): tuck upper-right radical compact & high so flat-na sweeps underneath (taper ~1.25)
#   - tb (上下结构: 春/翠/金/香/書/家): 上紧下松 (top ~42% compact, bottom radiating legs open)
#   - lr (左右结构: 枝/醉/紅/拂/殊/柯): 左收右放 (left radical lean ~35% width, right generous)
# ---------------------------------------------------------------------------
def reshape_character_medians(raw_medians, ids_str, cfg):
    font_medians = [mmah_median_to_font(m) for m in raw_medians if len(m) >= 1]
    if not font_medians:
        return []

    all_pts = [p for m in font_medians for p in m]
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    cx, cy = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
    bw = max(120.0, max_x - min_x)
    bh = max(120.0, max_y - min_y)

    n_st = len(font_medians)
    is_lr = bool(ids_str and ids_str.startswith("⿰"))
    is_tb = bool(ids_str and ids_str.startswith("⿱"))
    is_zouzhi = bool(ids_str and ids_str.startswith("⿺") and ("辶" in ids_str or "廴" in ids_str))
    is_enc = bool(ids_str and ids_str[0] in "⿴⿵⿶⿷⿸⿹⿺")
    nat_ar = bw / bh
    is_slender_box = (nat_ar < 0.80 and bw > 140.0 and bh > 260.0 and 3 <= n_st <= 9 and not is_lr and not is_zouzhi)

    ax = cfg["aspect_x"]
    ay = cfg["aspect_y"]
    if is_slender_box:
        # Authentic Song Huizong tall slender box (白/月/日/目/自/贝/身): razor-slender AR ~0.44-0.52!
        slender_x = 0.74 if nat_ar > 0.70 else (0.80 if nat_ar > 0.62 else 0.88)
        ax = ax * slender_x
        ay = ay * 1.05
    elif is_lr:
        # Measured Song Huizong LR mean AR = 1.053 (枝/和/柯/河/詩/錦/吟/浴/踏/化): liberate from 0.81x squish!
        ax = ax * 1.14
        ay = ay * 0.96
    elif is_zouzhi:
        # Measured Song Huizong 辶 mean AR = 1.047 (連/造/道/逢)
        ax = ax * 1.10
        ay = ay * 0.96
    elif is_tb:
        # Measured Song Huizong TB mean AR = 0.977 (雲/書/畫/金/忘/異/興/嘗/春/翠): open & poised!
        ax = ax * 1.10
        ay = ay * 0.96
    elif nat_ar < 0.72 and bw > 130.0 and bh > 220.0 and n_st >= 10:
        ax = min(1.08, ax * (1.0 + min(0.26, (0.72 - nat_ar) * 0.85)))
        ay = ay * 0.96
    elif nat_ar > 0.95 and bh > 180.0 and n_st >= 3:
        # Open/wide single & compound chars (共/重/也/玉/丹/寶): let them breathe at authentic width!
        ax = ax * 1.10
        ay = ay * 0.97

    # Identify tucked upper-right strokes for 走之底/建之底 (辶/廴)
    zouzhi_tucked = set()
    if is_zouzhi and n_st >= 5:
        # In MakeMeAHanzi stroke order, 辶/廴 (3 strokes: dot, z-turn, flat-na) are written LAST!
        # Verify the last stroke is indeed a long rightward low stroke (flat_na)
        last_m = font_medians[-1]
        if last_m[-1][0] - last_m[0][0] > 0.38 * bw and last_m[-1][1] < min_y + 0.35 * bh:
            zouzhi_tucked = set(range(n_st - 3))

    focal_x = cx
    focal_y = min_y + bh * 0.62
    if is_enc or n_st >= 18:
        pull = cfg["core_pull"] * 0.58
    elif n_st <= 6 and not is_lr and not is_tb:
        pull = cfg["core_pull"] * 1.12
    else:
        pull = cfg["core_pull"] * 0.86

    shear_k = math.tan(math.radians(cfg["kangjian_deg"] * 0.56))
    out_medians = []
    for s_idx, m in enumerate(font_medians):
        nm = []
        is_tucked = (s_idx in zouzhi_tucked)
        for x, y in m:
            px = 500.0 + (x - cx) * ax
            py = 400.0 + (y - cy) * ay

            nx = (x - focal_x) / (0.5 * bw + 1e-4)
            ny = (y - focal_y) / (0.5 * bh + 1e-4)
            r_norm = math.hypot(nx, ny)

            # V28.1 Liberated Shoujin Bone: Tight jewel-like core + radiating 長槍大戟 extremities!
            core_w = math.exp(-1.18 * r_norm * r_norm) * pull
            outer_boost = max(0.0, r_norm - 0.74) * 0.100
            px -= (px - 500.0) * (core_w - outer_boost)
            py -= (py - 446.0) * (core_w - outer_boost * 0.82)

            # Authentic Song Huizong trapezoidal posture (stronger on slender boxes 白/月/丹/日)
            taper_coeff = 0.072 if is_slender_box else 0.036
            taper_x = 1.0 + taper_coeff * max(-1.0, min(1.0, ny))
            px = 500.0 + (px - 500.0) * taper_x

            # Global Structural Kangjian Shear (authentic 3.5°-4.4° upward thrust)
            py += (px - 500.0) * shear_k

            if is_tucked:
                # 走之底/建之底 tucked upper-right radical: compact (0.78x width, 0.85x height) & lifted +40u!
                px = 532.0 + (px - 532.0) * 0.78
                py = 486.0 + (py - 486.0) * 0.85 + 40.0
            elif is_lr:
                # 左收右放 (authentic Song Huizong LR asymmetry)
                if x < cx - 0.02 * bw:
                    px = 500.0 + (px - 500.0) * 0.84
                    py += 14.0
                else:
                    px = 500.0 + (px - 500.0) * 1.08
            elif is_tb:
                # 上紧下松 (compact upper canopy, open radiating base)
                if y > cy:
                    py = 420.0 + (py - 420.0) * 0.86 + 18.0
                    px = 500.0 + (px - 500.0) * 0.92
                else:
                    py = 420.0 + (py - 420.0) * 1.07
                    px = 500.0 + (px - 500.0) * 1.06

            nm.append((px, py))
        out_medians.append(nm)
    out_medians = _reshape_radical_skeletons(out_medians, ids_str)
    return _taper_box_components(out_medians)


def compute_density_scale(n_strokes, total_len=None):
    """V20.0 Balanced stroke-length power-law weight equalizer: airier ultra-dense & full-enclosure glyphs!"""
    if total_len is not None and total_len > 100.0:
        lo = 0.60 if n_strokes >= 14 else 0.68
        return max(lo, min(1.22, (3350.0 / max(760.0, total_len)) ** 0.36))
    if n_strokes <= 2:
        return 1.28
    elif n_strokes <= 4:
        return 1.15
    elif n_strokes <= 7:
        return 1.02
    elif n_strokes <= 12:
        return 0.90
    elif n_strokes <= 17:
        return 0.80
    elif n_strokes <= 22:
        return 0.72
    else:
        return 0.65


def scrub_micro_contours(path_obj, min_area=180.0):
    cleaned = pathops.Path()
    for contour in path_obj.contours:
        if abs(contour.area) >= min_area:
            contour.draw(cleaned.getPen())
    return cleaned


def normalize_path_to_optical_frame(path_obj, n_strokes, cfg):
    """
    V12.0 Unified Optical Size Normalization (字面大小严格规整):
    Equalizes perceived visual area sqrt(bw * bh) across narrow, open, and dense boxy glyphs,
    so dense squares (蝶/造/爛) never look larger than open/sparse characters (上/下/元/月/夕)!
    """
    bounds = path_obj.bounds
    if bounds is None:
        return path_obj
    x0, y0, x1, y1 = bounds
    bw, bh = x1 - x0, y1 - y0
    if bw < 5.0 or bh < 5.0:
        return path_obj

    target_w = cfg["target_w"]
    target_h = cfg["target_h"]

    # Extreme 1D strokes (一, 丨, 二, 三) stay bound by box width/height
    sx = sy = 1.0
    if min(bw, bh) < 180.0:
        s = min(target_w / bw, target_h / bh)
        s = min(1.06, s)
        sx = sy = s
    else:
        # V28.2 Unified Optical Frame: tighten outer box caps & eliminate wide/tall height rollercoaster!
        eff_tw = min(target_w, 872.0)
        eff_th = min(target_h, 878.0)
        s_box = min(eff_tw / bw, eff_th / bh)
        fill_factor = min(bw, bh) / max(bw, bh)  # 1.0 for square, 0.6 for narrow
        if n_strokes <= 2:
            opt_target = 808.0
        elif n_strokes == 3 and fill_factor > 0.78 and max(bw, bh) < 700.0:
            opt_target = 792.0
        elif n_strokes in (4, 5) and (bw / bh) > 1.05 and fill_factor > 0.68:
            opt_target = 796.0
        elif n_strokes <= 7 and (bw / bh) < 0.68:
            opt_target = 742.0
        else:
            # Tight unified optical area target across all normal Hanzi (eliminates 6-7 stroke bloat vs 8+ stroke chars)
            opt_target = 820.0 - 10.0 * max(0.0, fill_factor - 0.80)
        s_area = opt_target / math.sqrt(bw * bh)
        s = min(s_box, s_area)
        s_max = 1.40 if n_strokes >= 4 else (1.36 if n_strokes == 3 else 1.32)
        s = max(0.74, min(s_max, s))
        sx = sy = s

        # Gentle anisotropic optical height harmonization (±9% max ratio) so wide chars (香/徑/依/露/銀/忘)
        # don't look noticeably shorter than tall neighbors (帖/幅/絹/的/扣) in continuous text!
        if n_strokes >= 4 and min(bw, bh) >= 240.0:
            out_w = bw * sx
            out_h = bh * sy
            if out_h < 788.0:
                boost_y = min(1.09, 788.0 / max(1.0, out_h))
                sy *= boost_y
                if out_w > 856.0:
                    sx *= max(0.95, 856.0 / out_w)
            elif out_h > 868.0:
                shrink_y = max(0.92, 868.0 / out_h)
                sy *= shrink_y

    # V13.0 Optical Centroid Alignment (fixes left/right gravity drift on asymmetric glyphs!)
    cx_box, cy_box = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    sum_a, sum_ax = 0.0, 0.0
    for cnt in path_obj.contours:
        r_c = RecordingPen()
        cnt.draw(r_c)
        pts_c = [p[0] for v, p in r_c.value if v in ("moveTo", "lineTo") and p]
        if len(pts_c) >= 3:
            a2 = 0.0
            ax2 = 0.0
            nc = len(pts_c)
            for i in range(nc):
                p0, p1 = pts_c[i], pts_c[(i + 1) % nc]
                cr = p0[0] * p1[1] - p1[0] * p0[1]
                a2 += cr
                ax2 += (p0[0] + p1[0]) * cr
            if abs(a2) > 1e-3:
                sum_a += a2
                sum_ax += ax2
    if abs(sum_a) > 100.0:
        cx_ink = sum_ax / (3.0 * sum_a)
        cx_ink = max(x0 + 0.25 * bw, min(x1 - 0.25 * bw, cx_ink))
        # V20.0 Clamp ink-centroid shift within ±16u of bbox center for rock-steady vertical/horizontal alignment!
        cx = max(cx_box - 16.0, min(cx_box + 16.0, 0.68 * cx_box + 0.32 * cx_ink))
    else:
        cx = cx_box
    cy = cy_box
    target_cy = 404.0
    tx = 500.0 - cx * sx
    ty = target_cy - cy * sy

    rec = RecordingPen()
    path_obj.draw(rec)
    out = pathops.Path()
    pen = out.getPen()
    for verb, pts in rec.value:
        tpts = tuple((pt[0] * sx + tx, pt[1] * sy + ty) for pt in pts)
        getattr(pen, verb)(*tpts)
    return out


def _path_ink_area(path_obj):
    return abs(sum(c.area for c in path_obj.contours))


def smooth_path_to_ttglyph(path_obj):
    tt_pen = TTGlyphPen(None)
    for contour in path_obj.contours:
        rec = RecordingPen()
        contour.draw(rec)
        pts = []
        for verb, cpts in rec.value:
            if verb == "moveTo":
                pts.append(cpts[0])
            elif verb == "lineTo":
                if not pts or math.hypot(cpts[0][0] - pts[-1][0], cpts[0][1] - pts[-1][1]) > 1.2:
                    pts.append(cpts[0])
            elif verb in ("curveTo", "qCurveTo"):
                if cpts and cpts[-1] is not None:
                    pts.append(cpts[-1])
        pts.reverse()
        if len(pts) < 3:
            continue
        if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1.2:
            pts.pop()
        if len(pts) < 3:
            continue

        pruned = []
        n = len(pts)
        for i in range(n):
            p_prev, p_cur, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
            v1x, v1y = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
            v2x, v2y = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
            l1, l2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
            if l1 < 1.2 or l2 < 1.2:
                continue
            cross = abs(v1x * v2y - v1y * v2x) / (l1 * l2)
            if cross > 0.025 or l1 > 45.0:
                pruned.append(p_cur)
        if len(pruned) < 3:
            pruned = pts

        m = len(pruned)
        sharp = []
        for i in range(m):
            p_prev, p_cur, p_next = pruned[(i - 1) % m], pruned[i], pruned[(i + 1) % m]
            v1x, v1y = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
            v2x, v2y = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
            l1, l2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
            if l1 < 1e-4 or l2 < 1e-4:
                sharp.append(True)
            else:
                cos_a = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y) / (l1 * l2)))
                sharp.append(math.degrees(math.acos(cos_a)) >= 34.0)

        if sharp[0]:
            start_pt = (round(pruned[0][0]), round(pruned[0][1]))
        else:
            start_pt = (round(0.5 * (pruned[-1][0] + pruned[0][0])), round(0.5 * (pruned[-1][1] + pruned[0][1])))

        tt_pen.moveTo(start_pt)
        for i in range(m):
            p_cur = pruned[i]
            p_next = pruned[(i + 1) % m]
            if sharp[i]:
                if i > 0:
                    tt_pen.lineTo((round(p_cur[0]), round(p_cur[1])))
                if not sharp[(i + 1) % m]:
                    mid = (round(0.5 * (p_cur[0] + p_next[0])), round(0.5 * (p_cur[1] + p_next[1])))
                    tt_pen.lineTo(mid)
            else:
                if sharp[(i + 1) % m]:
                    tt_pen.qCurveTo((round(p_cur[0]), round(p_cur[1])), (round(p_next[0]), round(p_next[1])))
                else:
                    mid = (round(0.5 * (p_cur[0] + p_next[0])), round(0.5 * (p_cur[1] + p_next[1])))
                    tt_pen.qCurveTo((round(p_cur[0]), round(p_cur[1])), mid)
        tt_pen.closePath()

    return tt_pen.glyph()


def compose_lr_medians(left_meds, right_meds, left_ratio=0.35):
    def fit(meds, x0, x1, y0, y1):
        pts = [p for m in meds for p in m]
        mx0, mx1 = min(p[0] for p in pts), max(p[0] for p in pts)
        my0, my1 = min(p[1] for p in pts), max(p[1] for p in pts)
        sx = (x1 - x0) / max(1.0, mx1 - mx0)
        sy = (y1 - y0) / max(1.0, my1 - my0)
        return [[[x0 + (p[0] - mx0) * sx, y0 + (p[1] - my0) * sy] for p in m] for m in meds]
    split_x = 80.0 + (940.0 - 80.0) * left_ratio
    return fit(left_meds, 75.0, split_x - 18.0, 95.0, 845.0) + fit(right_meds, split_x + 12.0, 945.0, 75.0, 865.0)


def reconstruct_shoujin_bones(medians, classified, stroke_variants, ids_str, char_bounds, cfg):
    """V28.1 Stage-2 Calligraphic Bone Reconstructor (瘦金骨架深度重构引擎):
    Breaks free from MakeMeAHanzi/UKai printed-Kai geometry using the exact per-stroke
    calligraphic roles from `select_stroke_variants`:
      1. Multi-horizontal stack compression (春/書/畫/重/玉/三): tightens secondary bars (0.82x)
         & adds crisp upward kangjian while liberating primary hero strokes.
      2. Per-stroke calligraphic kangjian & arch: steep +5.2° thrust on left-radical horizontals
         (枝/柯/連/和/錦/醉), subtle arch + rightward sweep on hero_chuizhu (一/玉/重/書/畫).
      3. 長槍大戟 sweeping liberation: proud high entry + whipped tail on long_whip_pie,
         graceful waist dip + extended sweeping foot on long_na_sweep / roof_na_cap / flat_na_boat.
      4. Proud vertical spear extension on central spine needle_v & primary straight_spear_vhook.
      5. High-shoulder / inward-tucking outer_crane_shoulder on free-standing turn_hv strokes.
    """
    n = len(medians)
    if n == 0:
        return medians

    # Scale dramatic expression by optical cut: Text stays calm for 12-16px reading, Display peaks!
    if cfg.get("style_en") == "Text":
        inten = 0.62
    elif cfg.get("is_display"):
        inten = 1.15
    else:
        inten = 1.00

    bx0, by0, bx1, by1 = char_bounds
    bw = max(120.0, bx1 - bx0)
    bh = max(120.0, by1 - by0)
    out = [list(m) for m in medians]

    # Identify multi-horizontal stacks (3+ overlapping horizontal bars like 春/書/畫/重/玉/三)
    h_indices = [i for i, (st, _) in enumerate(classified) if st in ("long_h", "short_h")]
    stacked_secondary_h = set()
    if len(h_indices) >= 3:
        # Group horizontals whose x-midpoints fall within 22% of char width of each other
        h_info = []
        for i in h_indices:
            m = out[i]
            x0, x1 = min(p[0] for p in m), max(p[0] for p in m)
            ym = 0.5 * (m[0][1] + m[-1][1])
            h_info.append((i, 0.5 * (x0 + x1), x1 - x0, ym))
        for idx_a, (i, xm, hlen, ym) in enumerate(h_info):
            peers = [j for j, xm2, _, _ in h_info if abs(xm2 - xm) < bw * 0.22]
            if len(peers) >= 3:
                v_i = stroke_variants.get(i, "")
                # Compress non-hero bars in the stack (keep hero_chuizhu wide & commanding!)
                if v_i in ("mid_bridge_h", "top_cap_h", "short_accent_h"):
                    stacked_secondary_h.add(i)

    def _tilt_around_mid(pts, extra_deg, sx=1.0, arch=0.0, ext_right=0.0):
        if len(pts) < 2:
            return pts
        p0, p1 = pts[0], pts[-1]
        mx = 0.5 * (p0[0] + p1[0])
        my = 0.5 * (p0[1] + p1[1])
        span_x = max(12.0, p1[0] - p0[0])
        tk = math.tan(math.radians(extra_deg))
        res = []
        for k, (x, y) in enumerate(pts):
            u = max(0.0, min(1.0, (x - p0[0]) / span_x))
            nx = mx + (x - mx) * sx + ext_right * (u ** 1.4)
            ny = y + (nx - mx) * tk + arch * math.sin(math.pi * u)
            res.append((nx, ny))
        return res

    for i in range(n):
        st, corners = classified[i]
        var = stroke_variants.get(i, "")
        m = out[i]
        if len(m) < 2:
            continue

        # A. HORIZONTALS: steep left-radical thrust, tight stacked cores, commanding hero arch
        if st in ("long_h", "short_h"):
            if var == "radical_tilt_h":
                out[i] = _tilt_around_mid(m, extra_deg=5.2 * inten, sx=0.96, arch=3.0 * inten)
            elif var == "hero_chuizhu":
                ext_r = min(42.0, bw * 0.058) * inten
                out[i] = _tilt_around_mid(m, extra_deg=-1.5 * inten, sx=1.04, arch=10.0 * inten, ext_right=ext_r)
            elif i in stacked_secondary_h:
                # Tightly knit secondary bars in 春/書/畫/重/玉 -> dramatic 收放对比!
                out[i] = _tilt_around_mid(m, extra_deg=3.2 * inten, sx=0.83, arch=3.5 * inten)
            elif var in ("mid_bridge_h", "top_cap_h"):
                out[i] = _tilt_around_mid(m, extra_deg=2.8 * inten, sx=0.94, arch=3.0 * inten)

        # B. LONG WHIP PIE (兰叶长撇): proud high entry + taut upper shaft + sweeping whipped tail!
        elif st == "long_pie" and var == "long_whip_pie":
            p0, p1 = m[0], m[-1]
            plen = polyline_length(m)
            if plen > 180.0:
                reach_x = min(46.0, plen * 0.085) * inten
                reach_y = min(22.0, plen * 0.040) * inten
                lift_top = min(14.0, plen * 0.028) * inten
                k_len = len(m) - 1
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    # Lift head slightly, tauten upper 40%, whip lower tail outward-left!
                    dx = -reach_x * (t ** 1.85)
                    dy = lift_top * ((1.0 - t) ** 2.2) - reach_y * (t ** 2.0)
                    nm.append((x + dx, y + dy))
                out[i] = nm

        # C. NA STROKES (长捺 / 屋顶捺 / 平捺): graceful waist dip + 長槍大戟 sweeping foot!
        elif st in ("long_na", "flat_na"):
            plen = polyline_length(m)
            k_len = len(m) - 1
            if var == "long_na_sweep" and plen > 160.0:
                ext_x = min(56.0, plen * 0.115) * inten
                ext_y = min(14.0, plen * 0.028) * inten
                waist_dip = min(14.0, plen * 0.030) * inten
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    dx = ext_x * (t ** 1.55)
                    dy = -waist_dip * math.sin(math.pi * t) - ext_y * (t ** 1.8)
                    nm.append((x + dx, y + dy))
                out[i] = nm
            elif var == "roof_na_cap" and plen > 130.0:
                ext_x = min(24.0, plen * 0.062) * inten
                ext_y = min(12.0, plen * 0.028) * inten
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    nm.append((x + ext_x * (t ** 1.45), y - ext_y * (t ** 1.6)))
                out[i] = nm
            elif var == "flat_na_boat" and plen > 200.0:
                ext_x = min(30.0, plen * 0.058) * inten
                wave_dip = min(16.0, plen * 0.030) * inten
                y_end = m[-1][1]
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    # Authentic 一波三折: graceful downward dip at t=0.42, then level buoyant horizontal tail!
                    dy_wave = -wave_dip * math.sin(math.pi * (t ** 0.88))
                    # Gently level the tail (lift right tip slightly to counter downward slope + global shear)
                    dy_level = 16.0 * inten * (max(0.0, t - 0.55) / 0.45) ** 1.4
                    nm.append((x + ext_x * (t ** 1.35), y + dy_wave + dy_level))
                out[i] = nm

        # D. CENTRAL SPINE VERTICALS & PRIMARY V-HOOKS (中竖 / 主竖钩: 書/畫/重/香/乘/河/柯/行)
        elif st == "vertical" and var == "needle_v":
            plen = polyline_length(m)
            if plen > 220.0:
                k_len = len(m) - 1
                ext_top = min(18.0, plen * 0.032) * inten
                ext_bot = min(24.0, plen * 0.042) * inten
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    dy = ext_top * ((1.0 - t) ** 2.0) - ext_bot * (t ** 2.0)
                    nm.append((x, y + dy))
                out[i] = nm
        elif st == "v_hook" and var == "straight_spear_vhook":
            plen = polyline_length(m)
            if plen > 220.0:
                k_len = len(m) - 1
                ext_bot = min(22.0, plen * 0.038) * inten
                nm = []
                for k, (x, y) in enumerate(m):
                    t = k / max(1, k_len)
                    nm.append((x, y - ext_bot * (t ** 1.8)))
                out[i] = nm

        # E. FREE-STANDING HIGH-SHOULDER TURN-HV (外框高耸肩角: 月/身/可/河/柯)
        elif st in ("turn_hv", "turn_hv_hook") and var in ("outer_crane_shoulder", "hook_spear_turn") and corners:
            c_idx = corners[0][0] if isinstance(corners[0], (tuple, list)) else corners[0]
            if 0 < c_idx < len(m) - 1:
                p0 = m[0]
                pc = m[c_idx]
                pe = m[-1]
                top_w = max(20.0, pc[0] - p0[0])
                leg_h = max(20.0, pc[1] - pe[1])
                if top_w > 70.0 and leg_h > 100.0:
                    sh_lift = min(18.0, top_w * 0.075) * inten
                    in_tuck = min(14.0, top_w * 0.050) * inten
                    nm = []
                    for idx_p, (x, y) in enumerate(m):
                        if idx_p <= c_idx:
                            u = max(0.0, min(1.0, (x - p0[0]) / top_w))
                            nm.append((x, y + sh_lift * u))
                        else:
                            f = max(0.0, min(1.0, (pc[1] - y) / leg_h))
                            nm.append((x - in_tuck * f, y + sh_lift * (1.0 - f)))
                    out[i] = nm

    return out



# ---------------------------------------------------------------------------
# V28.1 Authentic Song Huizong Real-Radical Contour Grafting Engine (真迹偏旁实廓嫁接)
# ---------------------------------------------------------------------------
import os as _os
import numpy as _np
from pathlib import Path as _Path
from scipy.ndimage import zoom as _nd_zoom, gaussian_filter as _nd_gauss
import contourpy as _contourpy
from skeleton_v2_engine import build_component_tree as _build_component_tree

_REAL_RADICAL_CACHE = {}

_REAL_RADICAL_SYNONYMS = {
    ("辶", "outer"): "辶_outer", ("⻍", "outer"): "辶_outer", ("⻌", "outer"): "辶_outer",
    ("辶", "left"): "辶_outer",  ("⻍", "left"): "辶_outer",  ("⻌", "left"): "辶_outer",
    ("艹", "top"): "艹_top",     ("艸", "top"): "艹_top",     ("⺾", "top"): "艹_top",
    ("宀", "top"): "宀_top",
    ("木", "left"): "木_left",
    ("氵", "left"): "氵_left",
    ("口", "left"): "口_left",
    ("口", "right"): "口_right",
    ("禾", "left"): "禾_left",
    ("糹", "left"): "糹_left",   ("糸", "left"): "糹_left",
    ("彳", "left"): "彳_left",
    ("扌", "left"): "扌_left",
    ("女", "left"): "女_left",
    ("王", "left"): "王_left",   ("⺩", "left"): "王_left",
    ("酉", "left"): "酉_left",
    ("亻", "left"): "亻_left",
    ("足", "left"): "足_left",   ("⻊", "left"): "足_left",
    ("巾", "left"): "巾_left",
    ("言", "left"): "言_left",
}

_REAL_RADICAL_WEIGHT_ERODE = {
    "Light":   +1.35,
    "Regular":  0.00,
    "Text":    -0.25,
    "Medium":  -0.75,
    "Display": -1.25,
    "Bold":    -1.65,
}

# Per-radical optical weight calibration (erode_px on 4x SDF grid, protecting thin hairlines!)
# Positive = slim heavy brush pools to match font's unified iron-wire optical grayness
_REAL_RADICAL_BASE_ERODE = {
    "口_right":  9.6,   # 君's 口 -> bitmap-calibrated iron-wire matching 如/扣/和 (was 1.13x)
    "口_left":   4.6,   # 吟's 口 -> crisp open counter matching 味/唱/吟 right half
    "羽_top":    4.8,
    "酉_left":   4.8,   # 醉's 酉 -> exact left-right parity with 星 in 醒
    "釒_left":   3.6,
    "糹_left":   6.4,   # 紅's 糹 -> bitmap-calibrated parity with right half (was 1.13x)
    "歹_left":   3.4,
    "巾_left":   4.5,   # 帖's 巾 -> bitmap-calibrated parity with 占/長/畐 (was 1.05x)
    "女_left":   3.4,   # 嫩's 女 -> slender parity in 如/好/妙
    "禾_left":   4.4,   # 和's 禾 -> bitmap-calibrated parity in 秋/科/程 (was 1.08x)
    "王_left":   5.7,   # 理's 王 -> bitmap-calibrated parity in 珠/珍/理 (was 1.21x)
    "足_left":   3.8,   # 踏's 足 -> bitmap-calibrated parity in 路/距/跳 (was 1.07x)
    "白_left":   2.4,
    "亻_left":   2.6,   # 化's 亻 -> bitmap-calibrated parity in 依/休/作 (was 1.04x)
    "艹_top":    3.4,   # 荷's 艹 -> bitmap-calibrated parity in 芳/花/草 (was 1.08x)
    "宀_top":    2.8,   # 家's 宀 -> bitmap-calibrated parity in 宣/安/定 (was 1.06x)
    "木_left":   3.8,   # 枝's 木 -> bitmap-calibrated parity in 林/松/柳 (was 1.13x)
    "言_left":   3.0,   # 詩's 言 -> bitmap-calibrated parity in 語/詩/謝 (was 1.06x)
    "彳_left":   1.2,   # 行's 彳 -> crisp parity in 徑/徐/待
    "扌_left":   3.2,   # 拂's 扌 -> bitmap-calibrated parity in 扣/打/持 (was 1.09x)
    "心_bottom": 1.2,
    "氵_left":   1.0,   # 浴's 氵 -> crisp water in 江/河/波
    "人_top":    0.5,
    "辶_outer":  2.8,   # 造's 辶 -> bitmap-calibrated sweeping boat in 道/遠/迷 (was 1.10x)
}

def _chaikin_closed(pts):
    n = len(pts)
    if n < 3:
        return pts
    out = []
    for i in range(n):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        out.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
        out.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
    return out

def _poly_area_abs(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5

def _get_real_radical_cache(weight_name):
    if weight_name in _REAL_RADICAL_CACHE:
        return _REAL_RADICAL_CACHE[weight_name]
    npz_path = _Path(__file__).resolve().parent.parent / "data" / "shoujin_real_radicals.npz"
    if not npz_path.exists():
        _REAL_RADICAL_CACHE[weight_name] = {}
        return {}
    import cv2 as _cv2
    from scipy.ndimage import distance_transform_edt as _edt, maximum_filter as _maxf
    w_delta = _REAL_RADICAL_WEIGHT_ERODE.get(weight_name, 0.0)
    raw = _np.load(npz_path)
    bank = {}
    for key in raw.files:
        arr = raw[key].astype(_np.float32)
        hi = _nd_gauss(_nd_zoom(arr, 4.0, order=3), sigma=1.0)
        H, W = hi.shape
        mask = hi > 122.0
        dt_in = _edt(mask)
        dt_out = _edt(~mask)
        sdf = dt_in - dt_out
        erode_px = _REAL_RADICAL_BASE_ERODE.get(key, 1.2) + w_delta
        if erode_px > 0.0:
            # Hairline-preserving adaptive SDF erosion: slims thick ink pools while protecting razor tips!
            min_keep = 1.8
            local_max_r = _maxf(dt_in, size=7)
            frac = _np.clip((local_max_r - min_keep) / max(1.2, erode_px * 1.15), 0.0, 1.0)
            eff_sdf = _nd_gauss(sdf - erode_px * frac, sigma=0.7)
        else:
            eff_sdf = _nd_gauss(sdf - erode_px, sigma=0.7)
        cg = _contourpy.contour_generator(z=eff_sdf)
        lines = cg.lines(0.0)
        contours = []
        for ln in lines:
            if len(ln) < 6:
                continue
            pts_arr = _np.array([[float(p[0]), float(H - p[1])] for p in ln], dtype=_np.float32).reshape(-1, 1, 2)
            approx = _cv2.approxPolyDP(pts_arr, epsilon=1.05, closed=True)
            pts = [(float(p[0][0]), float(p[0][1])) for p in approx]
            if len(pts) < 3 or _poly_area_abs(pts) < 42.0:
                continue
            pts = _chaikin_closed(pts)
            contours.append(pts)
        if not contours:
            continue
        xs = [p[0] for c in contours for p in c]
        ys = [p[1] for c in contours for p in c]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        rw = max(1.0, x1 - x0)
        rh = max(1.0, y1 - y0)
        norm_c = [[((x - x0) / rw, (y - y0) / rh) for (x, y) in c] for c in contours]
        bank[key] = (norm_c, rw / rh)
    _REAL_RADICAL_CACHE[weight_name] = bank
    return bank

def _build_real_radical_path(norm_contours, nat_ar, target_bbox, role, other_bbox=None):
    tx0, ty0, tx1, ty1 = target_bbox
    tw = max(45.0, tx1 - tx0)
    th = max(45.0, ty1 - ty0)
    # Give a subtle calligraphic pad so real brush silhouette matches median+stroke width
    pad_x = min(22.0, tw * 0.06)
    pad_y = min(22.0, th * 0.05)
    bx0, by0, bx1, by1 = tx0 - pad_x, ty0 - pad_y, tx1 + pad_x, ty1 + pad_y
    bw = max(50.0, bx1 - bx0)
    bh = max(50.0, by1 - by0)

    # Clamp aspect ratio to protect Song Huizong's authentic radical proportions
    cur_ar = bw / bh
    min_ar = nat_ar * 0.68
    max_ar = nat_ar * 1.42
    if cur_ar < min_ar:
        new_bh = bw / min_ar
        cy = 0.5 * (by0 + by1)
        by0, by1 = cy - 0.5 * new_bh, cy + 0.5 * new_bh
        bh = new_bh
    elif cur_ar > max_ar:
        new_bw = bh * max_ar
        if role == "left":
            bx1 = bx0 + new_bw
        elif role == "right":
            bx0 = bx1 - new_bw
        else:
            cx = 0.5 * (bx0 + bx1)
            bx0, bx1 = cx - 0.5 * new_bw, cx + 0.5 * new_bw
        bw = new_bw

    # Gentle negative-space guard against adjacent component collision
    if other_bbox is not None:
        ox0, oy0, ox1, oy1 = other_bbox
        if role == "left" and bx1 > ox0 - 18.0:
            shift = min(34.0, bx1 - (ox0 - 18.0))
            bx1 -= shift * 0.65
            bx0 -= shift * 0.35
            bw = max(45.0, bx1 - bx0)
        elif role == "right" and bx0 < ox1 + 18.0:
            shift = min(34.0, (ox1 + 18.0) - bx0)
            bx0 += shift * 0.65
            bx1 += shift * 0.35
            bw = max(45.0, bx1 - bx0)
        elif role == "top" and by0 < oy1 + 10.0:
            shift = min(24.0, (oy1 + 10.0) - by0)
            by0 += shift * 0.70
            by1 += shift * 0.30
            bh = max(45.0, by1 - by0)
        elif role == "bottom" and by1 > oy0 - 10.0:
            shift = min(24.0, by1 - (oy0 - 10.0))
            by1 -= shift * 0.70
            by0 -= shift * 0.30
            bh = max(45.0, by1 - by0)

    p = pathops.Path()
    pen = p.getPen()
    for c in norm_contours:
        if len(c) < 3:
            continue
        x0, y0 = bx0 + c[0][0] * bw, by0 + c[0][1] * bh
        pen.moveTo((x0, y0))
        for nx, ny in c[1:]:
            pen.lineTo((bx0 + nx * bw, by0 + ny * bh))
        pen.closePath()
    return pathops.simplify(p, pathops.FillType.EVEN_ODD)


def build_shoujin_glyph(raw_medians, ids_str, weight_name="Regular", alt_seed=0, matches=None):
    cfg = WEIGHT_CONFIGS[weight_name]
    medians = reshape_character_medians(raw_medians, ids_str, cfg)
    if not medians:
        return None

    all_pts = [p for m in medians for p in m]
    char_bounds = (min(p[0] for p in all_pts), min(p[1] for p in all_pts),
                   max(p[0] for p in all_pts), max(p[1] for p in all_pts))

    n_strokes = len(medians)
    total_len = sum(polyline_length(m) for m in medians)
    d_scale = compute_density_scale(n_strokes, total_len)

    # Pre-classify once (reused if closed-loop weight equalization triggers 2nd pass)
    classified = [classify_stroke(m, char_bounds) for m in medians]

    # V23.0 ss01 Calligraphic Flourish & Gossamer Silk-Thread Echoes (穠芳行楷游丝牵带) when alt_seed == 2
    eff_cfg = cfg
    if alt_seed == 2:
        eff_cfg = dict(cfg)
        eff_cfg["hero_ext"] = cfg["hero_ext"] * 1.12
        eff_cfg["kangjian_deg"] = cfg["kangjian_deg"] + 1.0

    # V28.1 Context-Aware Multi-Variant Stroke Selector (5 H / 4 Na / 4 Pie / 3 Turn-HV / 4 V)
    stroke_variants = select_stroke_variants(medians, classified, ids_str, char_bounds)

    # V28.1 Stage-2 Calligraphic Bone Reconstructor (摆脱 UKai 骨架束缚: 强抗肩 / 长枪大戟 / 叠横收放)
    medians = reconstruct_shoujin_bones(medians, classified, stroke_variants, ids_str, char_bounds, eff_cfg)

    # V28.1 Authentic Song Huizong Real-Radical Contour Grafting (31 real radicals covering 40.5% of Hanzi!)
    graft_nodes = []
    grafted_stroke_set = set()
    if matches and ids_str and len(matches) == n_strokes:
        rad_bank = _get_real_radical_cache(weight_name)
        if rad_bank:
            tree = _build_component_tree(ids_str, matches, n_strokes)
            for nd in tree.iter_nodes():
                if not nd.is_leaf() or len(nd.path) != 1:
                    continue
                if len(nd.stroke_indices) < 2 or len(nd.stroke_indices) >= n_strokes:
                    continue
                rkey = _REAL_RADICAL_SYNONYMS.get((nd.symbol, nd.role))
                if rkey is None and nd.symbol in ("辶", "⻍", "⻌"):
                    rkey = "辶_outer"
                if rkey == "月_left" and ids_str == "⿰月月":
                    rkey = None
                if rkey and rkey in rad_bank:
                    # Avoid double-grafting overlapping stroke indices
                    if any(si in grafted_stroke_set for si in nd.stroke_indices):
                        continue
                    graft_nodes.append((rkey, nd.role, list(nd.stroke_indices)))
                    grafted_stroke_set.update(nd.stroke_indices)

    # V28.2 Keep companion procedural stroke thickness 100% identical to non-grafted glyphs (no artificial thickening!)
    # Real radicals are instead bitmap-calibrated via _REAL_RADICAL_BASE_ERODE to match the unified font grayness.

    # Pre-build real-radical grafted paths once per glyph
    grafted_paths = []
    if graft_nodes:
        rad_bank = _get_real_radical_cache(weight_name)
        for rkey, role, s_idxs in graft_nodes:
            rpts = [p for si in s_idxs for p in medians[si]]
            if not rpts:
                continue
            tb = (min(p[0] for p in rpts), min(p[1] for p in rpts),
                  max(p[0] for p in rpts), max(p[1] for p in rpts))
            other_pts = [p for si in range(n_strokes) if si not in s_idxs for p in medians[si]]
            ob = None
            if other_pts:
                ob = (min(p[0] for p in other_pts), min(p[1] for p in other_pts),
                      max(p[0] for p in other_pts), max(p[1] for p in other_pts))
            norm_c, nat_ar = rad_bank[rkey]
            try:
                gp = _build_real_radical_path(norm_c, nat_ar, tb, role, ob)
                if gp is not None:
                    grafted_paths.append(gp)
            except Exception:
                # Fallback to procedural for this radical if anything fails
                for si in s_idxs:
                    grafted_stroke_set.discard(si)

    def _synth_and_norm(ds):
        sps = list(grafted_paths)
        for idx, (m, (stype, corners)) in enumerate(zip(medians, classified)):
            if idx in grafted_stroke_set:
                continue
            sp = synthesize_stroke_path(m, stype, corners, eff_cfg, ds, alt_seed + idx,
                                        variant=stroke_variants.get(idx))
            if sp is not None:
                sps.append(sp)
        # V23.0 Add delicate Song Huizong 游丝牵带 (hair-thin calligraphic silk bridges) for ss01 (alt_seed == 2)
        if alt_seed == 2 and len(medians) >= 2:
            silk_r = max(2.6, eff_cfg["shaft_r"] * ds * 0.22)
            bridges_added = 0
            for idx in range(len(medians) - 1):
                if bridges_added >= 2:
                    break
                if idx in grafted_stroke_set or (idx + 1) in grafted_stroke_set:
                    continue
                st1 = classified[idx][0]
                if st1 not in ("dot", "ti", "v_hook", "v_ti", "short_h", "turn_vh", "slant_hook"):
                    continue
                p_end = medians[idx][-1]
                p_nxt = medians[idx + 1][0]
                gap = math.hypot(p_nxt[0] - p_end[0], p_nxt[1] - p_end[1])
                if 28.0 <= gap <= 135.0:
                    mid_x = 0.5 * (p_end[0] + p_nxt[0]) + (p_nxt[1] - p_end[1]) * 0.12
                    mid_y = 0.5 * (p_end[1] + p_nxt[1]) - (p_nxt[0] - p_end[0]) * 0.12
                    bsamp = eval_quad_bezier(p_end, (mid_x, mid_y), p_nxt, 8)
                    brads = [silk_r * (0.65 + 0.35 * math.sin(math.pi * (k / 7.0))) for k in range(8)]
                    bp = _sweep_brush_ribbon(bsamp, brads, aspect_b=0.65, cap_start=False, cap_end=False)
                    if bp is not None:
                        sps.append(bp)
                        bridges_added += 1
        if not sps:
            return None
        try:
            mg = pathops_union(sps)
        except Exception:
            mg = sps[0]
            for sp in sps[1:]:
                try:
                    mg = pathops_union([mg, sp])
                except Exception:
                    pass
        mg = scrub_micro_contours(mg, min_area=180.0)
        return normalize_path_to_optical_frame(mg, n_strokes, eff_cfg)

    merged = _synth_and_norm(d_scale)
    if merged is None:
        return None

    # V23.0 Closed-Loop Optical Ink-Weight Equalizer (with sleeker cap on 2-3 stroke sparse glyphs like 了/七/又/几)
    if n_strokes >= 2 and len(grafted_stroke_set) < n_strokes:
        base_ink = {"Light": 79000.0, "Text": 106000.0, "Regular": 98000.0, "Medium": 112000.0, "Bold": 126000.0, "Display": 116000.0}.get(weight_name, 98000.0)
        stroke_factor = max(0.80, min(1.16, (max(2, n_strokes) / 9.0) ** 0.14))
        target_ink = base_ink * stroke_factor
        cur_ink = _path_ink_area(merged)
        if cur_ink > 5000.0:
            ratio = target_ink / cur_ink
            if ratio < 0.94 or ratio > 1.06:
                lo_adj = 0.58 if n_strokes >= 14 else 0.68
                hi_adj = 1.18 if n_strokes <= 3 else 1.24
                ds_adj = max(lo_adj, min(hi_adj, d_scale * (ratio ** 0.66)))
                if abs(ds_adj - d_scale) > 0.02:
                    merged2 = _synth_and_norm(ds_adj)
                    if merged2 is not None:
                        merged = merged2

    return smooth_path_to_ttglyph(merged)
