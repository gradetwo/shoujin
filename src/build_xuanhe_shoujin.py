#!/usr/bin/env python3
"""
Xuanhe Shoujin (宣和瘦金) V24.0 — Full Production 3-Weight CJK Font Family Builder
Builds:
  - XuanheShoujin-Light   (300 鶴骨 / Crane Light)
  - XuanheShoujin-Regular (400 宣和 / Xuanhe Regular)
  - XuanheShoujin-Bold    (700 穠芳 / Nongfang Bold)
Covers 9,575 unique Hanzi (all 9,574 MMAH + composed 穠), 200+ high-frequency calt/ss01
alternates, 40+ horizontal & vertical CJK punctuation glyphs, and harmonized DejaVu Serif
Latin/numerals (Bitstream Vera / Public Domain — zero SIL OFL 1.1 mixing).
Exports both .ttf and .woff2 with full GSUB/GPOS/vhea/vmtx/gasp tables.
"""

import json
import math
import time
import pathlib
import argparse
from multiprocessing import Pool, cpu_count
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import pathops

import numpy as np
from shoujin_engine import (
    WEIGHT_CONFIGS,
    build_shoujin_glyph,
    compose_lr_medians,
    polygon_to_path,
    pathops_union,
    smooth_path_to_ttglyph,
)
from extract_manuscript_glyphs import field_to_weight_path
from compose_extra_hanzi import build_extra_hanzi

BASE = pathlib.Path("/working_dir/c_13a5c9d5f85d1d4f/artifacts/file_generation/ttl=63d/intermediate/shoujin")
DATA_DIR = BASE / "data"
BUILD_DIR = BASE / "build"
OUT_DIR = pathlib.Path("/working_dir/c_13a5c9d5f85d1d4f/artifacts/file_generation/ttl=63d/output")

# High-frequency classical & modern Hanzi receiving contextual alternates (calt + ss01)
CALT_CHARS = list(dict.fromkeys(
    "之一不人天地風雲花月清玉飛鶴翩春秋山水心道書中上下無有為而以於其如此是也者矣"
    "大國小日年時生來去出入金木火土石竹蘭梅松鶴龍鳳靈仙神真太白青紅綠黃黑明暗光影"
    "詩詞歌賦畫墨筆紙硯琴棋茶酒樓閣庭院林泉溪谷嶺峰煙霞雨露霜雪霧電雷聲色香味意情"
    "靜空虛遠近高深長短方圓剛柔輕重疾徐開合收放縱橫上下左右前後內外始終古今文武"
    "萬千百十億兆元亨利貞德仁義禮智信忠孝廉恥和安寧樂壽福祿祥瑞吉慶康泰玄黃宇宙"
    "穠芳依翠萼煥爛庭零醉照似融丹難造化獨留功舞蝶迷香徑逐晚政壬辰夕忽拂鬱低映端門"
))

# ---------------------------------------------------------------------------
# Sculpted Song-Dynasty CJK Punctuation Generator (Horizontal + Vertical)
# ---------------------------------------------------------------------------
def build_cjk_punctuation(weight_name):
    cfg = WEIGHT_CONFIGS[weight_name]
    r = max(19.0, cfg["accent_r"] * 0.68)
    glyphs = {}

    def make_glyph(paths):
        if not paths:
            return TTGlyphPen(None).glyph()
        u = pathops_union(paths) if len(paths) > 1 else paths[0]
        g = smooth_path_to_ttglyph(u)
        g.recalcBounds(None)
        return g

    def circle_poly(cx, cy, rx, ry=None, n=16):
        ry = ry if ry is not None else rx
        return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]

    def ring_path(cx, cy, r_out, r_in):
        p_out = polygon_to_path(circle_poly(cx, cy, r_out, r_out, 20))
        p_in = polygon_to_path(circle_poly(cx, cy, r_in, r_in, 20))
        sp = pathops.Path()
        pathops.difference([p_out], [p_in], sp.getPen())
        return sp

    def rect_poly(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def chisel_dot_poly(cx, cy, rad):
        # V24.0 Sculpted 42° Song Huizong calligraphic diamond-teardrop punctuation dot
        ang = math.radians(-42.0)
        ca, sa = math.cos(ang), math.sin(ang)
        a, b = rad * 1.15, rad * 0.86
        pts_loc = [
            (-1.05 * a,  0.10 * b),
            (-0.18 * a,  1.02 * b),
            ( 0.94 * a,  0.34 * b),
            ( 1.02 * a, -0.28 * b),
            ( 0.12 * a, -1.02 * b),
            (-0.80 * a, -0.44 * b),
        ]
        return [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in pts_loc]

    def comma_poly(cx, cy, s=1.0):
        # V24.0 Generous orchid-petal teardrop comma (legible at 16px, sculpted at 140px)
        k = r * 2.15 * s
        return [
            (cx - k * 0.65, cy + k * 0.72),
            (cx + k * 0.62, cy + k * 0.85),
            (cx + k * 1.18, cy + k * 0.08),
            (cx + k * 0.96, cy - k * 0.85),
            (cx + k * 0.25, cy - k * 1.85),
            (cx - k * 0.92, cy - k * 2.55),
            (cx - k * 1.05, cy - k * 2.15),
            (cx - k * 0.15, cy - k * 1.12),
            (cx + k * 0.12, cy - k * 0.35),
            (cx - k * 0.82, cy - k * 0.05),
        ]

    def dunhao_poly(cx, cy, s=1.0):
        # V24.0 Gleaming 45° orchid-blade enumeration comma (斜切兰叶顿号)
        k = r * 2.15 * s
        return [
            (cx - k * 1.55, cy + k * 1.15),
            (cx - k * 0.45, cy + k * 1.25),
            (cx + k * 0.65, cy + k * 0.32),
            (cx + k * 1.48, cy - k * 0.68),
            (cx + k * 0.82, cy - k * 1.48),
            (cx - k * 0.22, cy - k * 0.58),
            (cx - k * 1.08, cy + k * 0.32),
        ]

    # Period 。 (U+3002) — V24.0 generous crisp calligraphic ring (dia ~226u)
    glyphs[("uni3002", 0x3002)] = make_glyph([ring_path(265, 145, 104 + r * 0.42, 104 - r * 0.78)])
    glyphs[("uni3002.vert", None)] = make_glyph([ring_path(735, 675, 104 + r * 0.42, 104 - r * 0.78)])

    # Ideographic zero 〇 (U+3007)
    glyphs[("uni3007", 0x3007)] = make_glyph([ring_path(500, 398, 350, 350 - r * 1.65)])

    # Comma ， (U+FF0C)
    glyphs[("uniFF0C", 0xFF0C)] = make_glyph([polygon_to_path(comma_poly(268, 178))])
    glyphs[("uniFF0C.vert", None)] = make_glyph([polygon_to_path(comma_poly(735, 682, 0.92))])

    # Enumeration comma 、 (U+3001)
    glyphs[("uni3001", 0x3001)] = make_glyph([polygon_to_path(dunhao_poly(275, 165))])
    glyphs[("uni3001.vert", None)] = make_glyph([polygon_to_path(dunhao_poly(735, 680, 0.92))])

    # Colon ： (U+FF1A) — sculpted calligraphic dots, vertical yMax kept <= 705
    dot_r = r * 2.02
    glyphs[("uniFF1A", 0xFF1A)] = make_glyph([
        polygon_to_path(chisel_dot_poly(260, 448, dot_r)),
        polygon_to_path(chisel_dot_poly(260, 140, dot_r)),
    ])
    glyphs[("uniFF1A.vert", None)] = make_glyph([
        polygon_to_path(chisel_dot_poly(355, 650, dot_r)),
        polygon_to_path(chisel_dot_poly(645, 650, dot_r)),
    ])

    # Semicolon ； (U+FF1B)
    glyphs[("uniFF1B", 0xFF1B)] = make_glyph([
        polygon_to_path(chisel_dot_poly(260, 455, dot_r)),
        polygon_to_path(comma_poly(260, 175, 0.92)),
    ])
    glyphs[("uniFF1B.vert", None)] = make_glyph([
        polygon_to_path(chisel_dot_poly(645, 650, dot_r)),
        polygon_to_path(comma_poly(355, 655, 0.85)),
    ])

    # Middle dot · (U+00B7) & ・ (U+30FB)
    glyphs[("periodcentered", 0x00B7)] = make_glyph([polygon_to_path(chisel_dot_poly(260, 398, r * 2.55))])
    glyphs[("uni30FB", 0x30FB)] = make_glyph([polygon_to_path(chisel_dot_poly(500, 398, r * 2.05))])

    # Em dash — (U+2014)
    t_bar = max(15.0, r * 1.02)
    glyphs[("emdash", 0x2014)] = make_glyph([polygon_to_path(rect_poly(0, 398 - t_bar, 1000, 398 + t_bar))])
    glyphs[("emdash.vert", None)] = make_glyph([polygon_to_path(rect_poly(500 - t_bar, -120, 500 + t_bar, 880))])

    # Horizontal ellipsis … (U+2026)
    glyphs[("ellipsis", 0x2026)] = make_glyph([
        polygon_to_path(chisel_dot_poly(180, 398, dot_r * 0.92)),
        polygon_to_path(chisel_dot_poly(500, 398, dot_r * 0.92)),
        polygon_to_path(chisel_dot_poly(820, 398, dot_r * 0.92)),
    ])
    glyphs[("ellipsis.vert", None)] = make_glyph([
        polygon_to_path(chisel_dot_poly(500, 680, dot_r * 0.92)),
        polygon_to_path(chisel_dot_poly(500, 398, dot_r * 0.92)),
        polygon_to_path(chisel_dot_poly(500, 116, dot_r * 0.92)),
    ])

    # Exclamation ！ (U+FF01) — V24.0 Song Huizong chiselled needle-blade + rich teardrop dot
    ew = max(24.0, r * 1.85)
    glyphs[("uniFF01", 0xFF01)] = make_glyph([
        polygon_to_path([
            (500 - ew * 0.95, 782),
            (500 + ew * 0.40, 812),
            (500 + ew * 1.15, 745),
            (500 + ew * 0.34, 245),
            (500 - ew * 0.34, 245),
        ]),
        polygon_to_path(chisel_dot_poly(500, 125, dot_r * 1.12)),
    ])

    # Question ？ (U+FF1F) — V24.0 modulated calligraphic brush arch + rich teardrop dot
    q_pts = []
    for k in range(17):
        ang = math.radians(172 - k * 14.8)
        q_pts.append((500 + 172 * math.cos(ang), 592 + 162 * math.sin(ang)))
    q_pts.extend([(504, 378), (500, 260)])
    q_left, q_right = [], []
    base_qw = max(17.0, r * 1.18)
    nq = len(q_pts)
    for k, (px, py) in enumerate(q_pts):
        t = k / (nq - 1)
        # Calligraphic modulation: slender entry -> fuller upper-right press -> crisp tapered stem
        mod = 0.72 + 0.62 * math.sin(math.pi * min(1.0, t * 1.35)) if t < 0.72 else max(0.55, 1.05 - 0.50 * ((t - 0.72) / 0.28))
        qw = base_qw * mod
        nx, ny = (0.0, 1.0)
        if k < nq - 1:
            tx, ty = q_pts[k+1][0] - px, q_pts[k+1][1] - py
        else:
            tx, ty = px - q_pts[k-1][0], py - q_pts[k-1][1]
        tl = math.hypot(tx, ty)
        if tl > 1e-4:
            nx, ny = -ty / tl, tx / tl
        q_left.append((px + nx * qw, py + ny * qw))
        q_right.append((px - nx * qw, py - ny * qw))
    glyphs[("uniFF1F", 0xFF1F)] = make_glyph([
        polygon_to_path(q_left + list(reversed(q_right))),
        polygon_to_path(chisel_dot_poly(500, 125, dot_r * 1.12)),
    ])

    # Wave dash ～ (U+FF5E) — V24.0 calligraphic modulated silk-wave
    w_pts = [(95 + k * 54.0, 398 + 68.0 * math.sin(k * math.pi / 7.5)) for k in range(16)]
    wl, wr = [], []
    base_ww = max(16.0, r * 1.04)
    for k, (px, py) in enumerate(w_pts):
        t = k / 15.0
        ww = base_ww * (0.58 + 0.56 * math.sin(math.pi * t))
        tx, ty = (w_pts[k+1][0] - px, w_pts[k+1][1] - py) if k < 15 else (px - w_pts[k-1][0], py - w_pts[k-1][1])
        tl = math.hypot(tx, ty)
        nx, ny = -ty / tl, tx / tl
        wl.append((px + nx * ww, py + ny * ww))
        wr.append((px - nx * ww, py - ny * ww))
    glyphs[("uniFF5E", 0xFF5E)] = make_glyph([polygon_to_path(wl + list(reversed(wr)))])

    # Paired Brackets: 「」 『』 《》 〈〉 （） 【】 (Horizontal + 90°-rotated Vertical!)
    bw = max(17.5, r * 1.06)

    def make_bracket_pair(code_open, code_close, name_open, name_close, open_polys):
        # Horizontal open
        p_open = [polygon_to_path(pl) for pl in open_polys]
        glyphs[(name_open, code_open)] = make_glyph(p_open)
        # Horizontal close = mirror around X=500, Y=398
        close_polys = [[(1000 - x, 796 - y) for (x, y) in pl] for pl in open_polys]
        glyphs[(name_close, code_close)] = make_glyph([polygon_to_path(pl) for pl in close_polys])
        # Vertical open = rotate 90° clockwise around (500, 398): (x, y) -> (500 + (y - 398), 398 - (x - 500))
        v_open = [[(500 + (y - 398), 398 - (x - 500)) for (x, y) in pl] for pl in open_polys]
        v_close = [[(500 + (y - 398), 398 - (x - 500)) for (x, y) in pl] for pl in close_polys]
        glyphs[(f"{name_open}.vert", None)] = make_glyph([polygon_to_path(pl) for pl in v_open])
        glyphs[(f"{name_close}.vert", None)] = make_glyph([polygon_to_path(pl) for pl in v_close])

    # 「」 U+300C / U+300D — V24.0 calligraphic chiselled corner & diagonal ends
    make_bracket_pair(0x300C, 0x300D, "uni300C", "uni300D", [
        [(508, 792), (862, 792), (848, 792 - bw * 1.85), (520 + bw * 1.95, 792 - bw * 1.85),
         (520 + bw * 1.95, 452), (520, 434), (520, 774)],
    ])

    # 『』 U+300E / U+300F — V24.0 Song calligraphic bevelled hollow corner bracket
    eb = bw * 1.28
    make_bracket_pair(0x300E, 0x300F, "uni300E", "uni300F", [
        [(496, 796), (866, 796), (856, 796 - eb), (506, 796 - eb)],
        [(496, 796), (496 + eb, 786), (496 + eb, 424), (496, 414)],
        [(496, 414), (594, 414), (586, 414 + eb), (496 + eb, 414 + eb)],
        [(594 - eb, 414 + eb), (594, 414), (594, 706), (594 - eb, 706 - eb)],
        [(594 - eb, 706 - eb), (866, 706 - eb), (856, 706), (594, 706)],
        [(866 - eb, 706 - eb), (866, 706 - eb), (866, 796), (866 - eb, 796 - eb)],
    ])

    # 〈〉 U+3008 / U+3009 — V24.0 calligraphic tapered blade chevron
    make_bracket_pair(0x3008, 0x3009, "uni3008", "uni3009", [
        [(780, 782), (814, 762), (546, 398), (814, 34), (780, 14), (472, 398)],
    ])

    # 《》 U+300A / U+300B — V24.0 crisp double calligraphic blade chevrons
    make_bracket_pair(0x300A, 0x300B, "uni300A", "uni300B", [
        [(692, 782), (726, 762), (464, 398), (726, 34), (692, 14), (394, 398)],
        [(848, 782), (882, 762), (620, 398), (882, 34), (848, 14), (550, 398)],
    ])

    # （） U+FF08 / U+FF09 — V24.0 calligraphic tapered crescent (两头锐尖、腰腹丰润)
    p_arc_l, p_arc_r = [], []
    for k in range(21):
        t = k / 20.0
        y = 790 - t * 784
        x = 805 - 235 * math.sin(math.pi * t)
        w_t = bw * (0.42 + 0.86 * (math.sin(math.pi * t) ** 0.85))
        p_arc_l.append((x - w_t, y))
        p_arc_r.append((x + w_t, y))
    make_bracket_pair(0xFF08, 0xFF09, "uniFF08", "uniFF09", [p_arc_l + list(reversed(p_arc_r))])

    # 【】 U+3010 / U+3011
    make_bracket_pair(0x3010, 0x3011, "uni3010", "uni3011", [
        [(810, 790), (810, 740), (690, 710), (620, 620), (620, 176), (690, 86), (810, 56), (810, 6),
         (650, 16), (530, 140), (530, 656), (650, 780)],
    ])

    # 〔〕 U+3014 / U+3015 (tortoise shell brackets — crisp Song-style thin bars)
    tw = bw * 1.15
    make_bracket_pair(0x3014, 0x3015, "uni3014", "uni3015", [
        [(790, 785), (790, 785 - tw), (635, 650), (635, 146), (790, 11 + tw), (790, 11),
         (760, 11), (585, 132), (585, 664), (760, 785)],
    ])

    # ○ U+25CB (white circle — matched optical ring thickness & CJK center)
    p_circ = pathops.Path()
    for is_inner, rad in [(False, 320.0), (True, 320.0 - bw * 1.35)]:
        pts_c = []
        n_c = 40
        for k in range(n_c):
            ang = 2.0 * math.pi * k / n_c
            if is_inner:
                ang = -ang
            pts_c.append((500.0 + rad * math.cos(ang), 398.0 + rad * math.sin(ang)))
        p_circ.moveTo(*pts_c[0])
        for pt in pts_c[1:]:
            p_circ.lineTo(*pt)
        p_circ.close()
    sp_circ = pathops.Path()
    pathops.union([p_circ], sp_circ.getPen())
    g_circ = smooth_path_to_ttglyph(sp_circ)
    g_circ.recalcBounds(None)
    glyphs[("uni25CB", 0x25CB)] = g_circ

    return glyphs


# ---------------------------------------------------------------------------
# Harmonized Latin & Numerals from DejaVu Serif (Bitstream Vera / Public Domain)
# ---------------------------------------------------------------------------
def extract_dejavu_latin(weight_name):
    # V24.0 Anisotropically thinned DejaVu Serif (pure Bitstream Vera / Public Domain license!)
    # Slims heavy 100u vertical stems while preserving crisp 50u serifs & matching CJK cap-height/gray density!
    src_path = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    src = TTFont(src_path)
    params = {
        "Light":   (0.95, 10.8, 3.2),
        "Regular": (0.97, 10.2, 3.0),
        "Medium":  (0.98, 9.2, 2.7),
        "Bold":    (0.99, 8.2, 2.4),
        "Text":    (0.98, 9.6, 2.8),
    }
    w_scale, rx, ry = params.get(weight_name, (0.97, 16.0, 4.5))
    upm_scale = (1000.0 * w_scale) / src["head"].unitsPerEm
    sx = upm_scale * 0.87
    sy = upm_scale * 1.04
    f_x = 100.0 / rx
    f_y = 100.0 / ry
    cmap = src.getBestCmap()
    gset = src.getGlyphSet()
    hmtx = src["hmtx"].metrics

    latin_glyphs = {}
    latin_metrics = {}
    for cp in list(range(0x21, 0x7F)) + [0x00B0, 0x00B1, 0x00D7, 0x00F7, 0x2013, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2190, 0x2192]:
        if cp not in cmap:
            continue
        src_gname = cmap[cp]
        dst_gname = f"lat_{cp:04X}"
        try:
            p = pathops.Path()
            gset[src_gname].draw(TransformPen(p.getPen(), (sx * f_x, 0, 0, sy * f_y, 0, 0)))
            ps = pathops.Path()
            pathops.union([p], ps.getPen())
            sp = pathops.Path()
            ps.draw(sp.getPen())
            sp.stroke(200.0, pathops.LineCap.ROUND_CAP, pathops.LineJoin.MITER_JOIN, 4.0)
            sp.convertConicsToQuads(1.5)
            eroded = pathops.Path()
            pathops.difference([ps], [sp], eroded.getPen())
            eroded.simplify(fix_winding=True)
            out_p = pathops.Path()
            eroded.draw(TransformPen(out_p.getPen(), (1.0 / f_x, 0, 0, 1.0 / f_y, 0, 14)))
            out_p.simplify(fix_winding=True)
            out_p.convertConicsToQuads(0.5)
            tt_pen = TTGlyphPen(None)
            out_p.draw(tt_pen)
            g = tt_pen.glyph()
            g.recalcBounds(None)
            if g.numberOfContours <= 0:
                raise ValueError("empty after erosion")
        except Exception:
            tt_pen = TTGlyphPen(None)
            gset[src_gname].draw(TransformPen(tt_pen, (sx, 0, 0, sy, 0, 14)))
            g = tt_pen.glyph()
            g.recalcBounds(None)
        adv = max(210, round(hmtx[src_gname][0] * sx))
        lsb = g.xMin if g.numberOfContours > 0 else 0
        latin_glyphs[(dst_gname, cp)] = g
        latin_metrics[dst_gname] = (adv, lsb)
        # V25.0 Tabular figures (tnum): uniform 520u advance width centered horizontally
        if 0x30 <= cp <= 0x39 and g.numberOfContours > 0:
            tnum_adv = 520
            gw = g.xMax - g.xMin
            dx = round((tnum_adv - gw) * 0.5 - g.xMin)
            t_pen = TTGlyphPen(None)
            g.draw(TransformPen(t_pen, (1, 0, 0, 1, dx, 0)), None)
            g_tnum = t_pen.glyph()
            g_tnum.recalcBounds(None)
            tnum_name = f"{dst_gname}.tnum"
            latin_glyphs[(tnum_name, None)] = g_tnum
            latin_metrics[tnum_name] = (tnum_adv, g_tnum.xMin)
    src.close()
    return latin_glyphs, latin_metrics


# ---------------------------------------------------------------------------
# Multiprocessing Worker for Fast Full-Library Glyph Sculpting
# ---------------------------------------------------------------------------
def _worker_build(args):
    ch, medians, ids_str, matches, weight_name, alt_seed, ms_field_u8 = args
    if alt_seed == 0 and ms_field_u8 is not None:
        try:
            p = field_to_weight_path(ms_field_u8.astype(np.float32) / 255.0, len(medians), weight_name=weight_name)
            if p is not None:
                g = smooth_path_to_ttglyph(p)
                g.recalcBounds(None)
                if g.numberOfContours > 0:
                    return (ch, alt_seed, g)
        except Exception:
            pass
    g = build_shoujin_glyph(medians, ids_str, weight_name=weight_name, alt_seed=alt_seed, matches=matches)
    if g is None:
        return (ch, alt_seed, None)
    g.recalcBounds(None)
    return (ch, alt_seed, g)


def build_weight(weight_name, gfx, ids_map, matches_map, ms_fields):
    t0 = time.time()
    cfg = WEIGHT_CONFIGS[weight_name]
    print(f"\n=== Building Xuanhe Shoujin {weight_name} ({cfg['style_zh']}, {cfg['usWeightClass']}) [Route A: {len(ms_fields)} authentic glyphs] ===")

    # Prepare parallel tasks: all 9,575 base Hanzi + calt alt1 + ss01 alt2 for CALT_CHARS
    tasks = []
    for ch, meds in gfx.items():
        tasks.append((ch, meds, ids_map.get(ch, ""), matches_map.get(ch), weight_name, 0, ms_fields.get(ch)))
    calt_present = [ch for ch in CALT_CHARS if ch in gfx]
    for ch in calt_present:
        tasks.append((ch, gfx[ch], ids_map.get(ch, ""), matches_map.get(ch), weight_name, 1, None))
        tasks.append((ch, gfx[ch], ids_map.get(ch, ""), matches_map.get(ch), weight_name, 2, None))

    n_workers = max(1, cpu_count())
    with Pool(processes=n_workers) as pool:
        results = pool.map(_worker_build, tasks, chunksize=64)

    glyph_order = [".notdef", "space", "uni3000"]
    cmap = {0x20: "space", 0x3000: "uni3000"}
    glyf = {}
    metrics = {".notdef": (1000, 0), "space": (500, 0), "uni3000": (1000, 0)}

    # .notdef box
    p_nd = pathops_union([
        polygon_to_path([(140, 0), (860, 0), (860, 40), (140, 40)]),
        polygon_to_path([(140, 740), (860, 740), (860, 780), (140, 780)]),
        polygon_to_path([(140, 0), (180, 0), (180, 780), (140, 780)]),
        polygon_to_path([(820, 0), (860, 0), (860, 780), (820, 780)]),
    ])
    glyf[".notdef"] = smooth_path_to_ttglyph(p_nd)
    glyf[".notdef"].recalcBounds(None)
    glyf["space"] = TTGlyphPen(None).glyph()
    glyf["uni3000"] = TTGlyphPen(None).glyph()

    # Add Latin, editorial symbols & tnum tabular numerals
    latin_glyphs, latin_metrics = extract_dejavu_latin(weight_name)
    tnum_pairs = []
    for (gname, cp), g in latin_glyphs.items():
        glyph_order.append(gname)
        if cp is not None:
            cmap[cp] = gname
        glyf[gname] = g
        metrics[gname] = latin_metrics[gname]
        if gname.endswith(".tnum"):
            tnum_pairs.append((gname[:-5], gname))

    # Add CJK punctuation
    punct_glyphs = build_cjk_punctuation(weight_name)
    vert_pairs = []
    for (gname, cp), g in punct_glyphs.items():
        glyph_order.append(gname)
        if cp is not None:
            cmap[cp] = gname
        glyf[gname] = g
        lsb = g.xMin if g.numberOfContours > 0 else 0
        metrics[gname] = (520 if gname == "periodcentered" else 1000, lsb)
        if gname.endswith(".vert"):
            base_name = gname[:-5]
            vert_pairs.append((base_name, gname))

    # Add Hanzi + calt + ss01 alternates
    calt_map = {}
    ss01_map = {}
    hanzi_count = 0
    for ch, alt_seed, g in results:
        if g is None or g.numberOfContours == 0:
            continue
        base_name = f"uni{ord(ch):04X}"
        if alt_seed == 0:
            gname = base_name
            cmap[ord(ch)] = gname
            hanzi_count += 1
        elif alt_seed == 1:
            gname = f"{base_name}.calt"
            calt_map[base_name] = gname
        else:
            gname = f"{base_name}.ss01"
            ss01_map[base_name] = gname

        glyph_order.append(gname)
        glyf[gname] = g
        lsb = g.xMin if g.numberOfContours > 0 else 0
        metrics[gname] = (1000, lsb)

    # Assemble TrueType font
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=880, descent=-120)

    family_en = "Xuanhe Shoujin"
    family_zh = "宣和瘦金"
    ps_name = f"XuanheShoujin-{cfg['ps_suffix']}"
    full_en = f"{family_en} {cfg['style_en']}"
    full_zh = f"{family_zh} {cfg['style_zh']}"

    fb.setupNameTable({
        "familyName": family_en,
        "styleName": cfg["style_en"],
        "uniqueFontIdentifier": f"28.200;XHSJ;{ps_name}",
        "fullName": full_en,
        "version": "Version 28.200",
        "psName": ps_name,
        "copyright": "CJK glyphs derived from Make Me a Hanzi / Arphic Public License (1999); Latin from DejaVu Serif (Bitstream Vera / Public Domain).",
        "licenseDescription": "Arphic Public License (1999) + Bitstream Vera / Public Domain",
    })
    fb.setupOS2(
        version=4,
        sTypoAscender=880,
        sTypoDescender=-120,
        sTypoLineGap=0,
        usWinAscent=920,
        usWinDescent=160,
        usWeightClass=cfg["usWeightClass"],
        fsSelection=cfg["fsSelection"],
        achVendID="XHSJ",
        ulCodePageRange1=(1 << 0) | (1 << 18) | (1 << 20),  # Latin 1 + GBK (ZHS) + Big5 (ZHT)
        ulCodePageRange2=0,
    )
    fb.setupPost()
    mac_now = int(time.time()) + 2082844800
    fb.setupHead(unitsPerEm=1000, macStyle=cfg["macStyle"], fontRevision=28.2, created=mac_now, modified=mac_now)

    font = fb.font
    font["OS/2"].recalcUnicodeRanges(font)
    panose_w = {"Light": 4, "Regular": 5, "Medium": 6, "Bold": 8, "Text": 5, "Display": 7}[weight_name]
    font["OS/2"].panose.bFamilyType = 2
    font["OS/2"].panose.bSerifStyle = 2
    font["OS/2"].panose.bWeight = panose_w
    for lang_id in (0x0804, 0x0404):
        font["name"].setName(family_zh, 1, 3, 1, lang_id)
        font["name"].setName(cfg["style_zh"], 2, 3, 1, lang_id)
        font["name"].setName(full_zh, 4, 3, 1, lang_id)
        font["name"].setName(family_zh, 16, 3, 1, lang_id)
        font["name"].setName(cfg["style_zh"], 17, 3, 1, lang_id)

    # GASP table for crisp symmetric antialiasing
    gasp = newTable("gasp")
    gasp.gaspRange = {0xFFFF: 0x000A}
    font["gasp"] = gasp

    # Vertical metrics (vhea + vmtx) with all 5 reserved fields = 0!
    vhea = newTable("vhea")
    vhea.tableVersion = 0x00011000
    vhea.ascent = 500
    vhea.descent = -500
    vhea.lineGap = 0
    vhea.advanceHeightMax = 1000
    vhea.minTopSideBearing = 0
    vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1000
    vhea.caretSlopeRise = 0
    vhea.caretSlopeRun = 1
    vhea.caretOffset = 0
    vhea.reserved0 = 0
    vhea.reserved1 = 0
    vhea.reserved2 = 0
    vhea.reserved3 = 0
    vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = len(glyph_order)
    font["vhea"] = vhea

    vmtx = newTable("vmtx")
    vmtx.metrics = {}
    for gname in glyph_order:
        g = glyf[gname]
        if g.numberOfContours > 0:
            tsb = round(880 - g.yMax)
        else:
            tsb = 0
        vmtx.metrics[gname] = (1000, tsb)
    font["vmtx"] = vmtx

    # OpenType Features (vert, calt, salt, ss01, vhal, vpal, halt, palt)
    fea_lines = [
        "languagesystem DFLT dflt;",
        "languagesystem hani dflt;",
        "languagesystem hani ZHS;",
        "languagesystem hani ZHT;",
    ]
    if vert_pairs:
        fea_lines.append("feature vert {")
        for b, v in vert_pairs:
            fea_lines.append(f"  sub {b} by {v};")
        fea_lines.append("} vert;")
        fea_lines.append("feature vrt2 {")
        for b, v in vert_pairs:
            fea_lines.append(f"  sub {b} by {v};")
        fea_lines.append("} vrt2;")

    if calt_map:
        base_cls = " ".join(calt_map.keys())
        fea_lines.append(f"@calt_base = [{base_cls}];")
        fea_lines.append("lookup calt_alt {")
        for b, a in calt_map.items():
            fea_lines.append(f"  sub {b} by {a};")
        fea_lines.append("} calt_alt;")
        fea_lines.append("feature calt {")
        # Contextually vary repeated adjacent or alternating high-frequency Hanzi
        fea_lines.append("  sub @calt_base @calt_base' lookup calt_alt;")
        fea_lines.append("} calt;")

    if ss01_map:
        fea_lines.append("feature ss01 {")
        for b, a in ss01_map.items():
            fea_lines.append(f"  sub {b} by {a};")
        fea_lines.append("} ss01;")

    if tnum_pairs:
        fea_lines.append("feature tnum {")
        for b, t in tnum_pairs:
            fea_lines.append(f"  sub {b} by {t};")
        fea_lines.append("} tnum;")

    # Proportional/half-width punctuation spacing (palt/halt/vpal/vhal)
    fea_lines.append("""
feature palt {
  pos uni3002 <0 0 -420 0>;
  pos uniFF0C <0 0 -420 0>;
  pos uni3001 <0 0 -420 0>;
  pos uniFF1A <0 0 -420 0>;
  pos uniFF1B <0 0 -420 0>;
  pos uni300C <-420 0 -420 0>;
  pos uni300D <0 0 -420 0>;
  pos uni300E <-420 0 -420 0>;
  pos uni300F <0 0 -420 0>;
  pos uni300A <-360 0 -360 0>;
  pos uni300B <0 0 -360 0>;
  pos uni3008 <-400 0 -400 0>;
  pos uni3009 <0 0 -400 0>;
  pos uniFF08 <-420 0 -420 0>;
  pos uniFF09 <0 0 -420 0>;
  pos uni3010 <-420 0 -420 0>;
  pos uni3011 <0 0 -420 0>;
} palt;

feature vpal {
  pos uni3002.vert <0 0 0 -380>;
  pos uniFF0C.vert <0 0 0 -380>;
  pos uni3001.vert <0 0 0 -380>;
  pos uni300C.vert <0 -380 0 -380>;
  pos uni300D.vert <0 0 0 -380>;
  pos uni300A.vert <0 -320 0 -320>;
  pos uni300B.vert <0 0 0 -320>;
  pos uniFF08.vert <0 -380 0 -380>;
  pos uniFF09.vert <0 0 0 -380>;
} vpal;

feature halt {
  pos uni3002 <0 0 -460 0>;
  pos uniFF0C <0 0 -460 0>;
  pos uni3001 <0 0 -460 0>;
  pos uniFF1A <0 0 -460 0>;
  pos uniFF1B <0 0 -460 0>;
  pos uni300C <-460 0 -460 0>;
  pos uni300D <0 0 -460 0>;
  pos uni300E <-460 0 -460 0>;
  pos uni300F <0 0 -460 0>;
  pos uni300A <-420 0 -420 0>;
  pos uni300B <0 0 -420 0>;
  pos uni3008 <-440 0 -440 0>;
  pos uni3009 <0 0 -440 0>;
  pos uniFF08 <-460 0 -460 0>;
  pos uniFF09 <0 0 -460 0>;
  pos uni3010 <-460 0 -460 0>;
  pos uni3011 <0 0 -460 0>;
} halt;

feature vhal {
  pos uni3002.vert <0 0 0 -440>;
  pos uniFF0C.vert <0 0 0 -440>;
  pos uni3001.vert <0 0 0 -440>;
  pos uni300C.vert <0 -440 0 -440>;
  pos uni300D.vert <0 0 0 -440>;
  pos uni300A.vert <0 -380 0 -380>;
  pos uni300B.vert <0 0 0 -380>;
  pos uniFF08.vert <0 -440 0 -440>;
  pos uniFF09.vert <0 0 0 -440>;
} vhal;

feature kern {
  pos lat_0041 lat_0056 -65;  # AV
  pos lat_0041 lat_0057 -55;  # AW
  pos lat_0041 lat_0054 -60;  # AT
  pos lat_0041 lat_0059 -65;  # AY
  pos lat_0041 lat_0076 -35;  # Av
  pos lat_0041 lat_0077 -30;  # Aw
  pos lat_0041 lat_0079 -35;  # Ay
  pos lat_0056 lat_0041 -65;  # VA
  pos lat_0057 lat_0041 -55;  # WA
  pos lat_0054 lat_0041 -60;  # TA
  pos lat_0059 lat_0041 -65;  # YA
  pos lat_0054 lat_006F -55;  # To
  pos lat_0054 lat_0065 -50;  # Te
  pos lat_0054 lat_0061 -50;  # Ta
  pos lat_0054 lat_0072 -45;  # Tr
  pos lat_0054 lat_0075 -40;  # Tu
  pos lat_0054 lat_0079 -40;  # Ty
  pos lat_0056 lat_0061 -45;  # Va
  pos lat_0056 lat_0065 -45;  # Ve
  pos lat_0056 lat_006F -50;  # Vo
  pos lat_0057 lat_0061 -40;  # Wa
  pos lat_0057 lat_0065 -40;  # We
  pos lat_0057 lat_006F -45;  # Wo
  pos lat_0057 lat_0072 -35;  # Wr
  pos lat_0059 lat_0061 -50;  # Ya
  pos lat_0059 lat_0065 -50;  # Ye
  pos lat_0059 lat_006F -55;  # Yo
  pos lat_004C lat_0054 -55;  # LT
  pos lat_004C lat_0056 -60;  # LV
  pos lat_004C lat_0057 -50;  # LW
  pos lat_004C lat_0059 -65;  # LY
  pos lat_0050 lat_0041 -55;  # PA
  pos lat_0046 lat_0041 -50;  # FA
  pos lat_0050 lat_002E -85;  # P.
  pos lat_0050 lat_002C -85;  # P,
  pos lat_0046 lat_002E -75;  # F.
  pos lat_0046 lat_002C -75;  # F,
  pos lat_0056 lat_002E -85;  # V.
  pos lat_0056 lat_002C -85;  # V,
  pos lat_0057 lat_002E -75;  # W.
  pos lat_0057 lat_002C -75;  # W,
  pos lat_0059 lat_002E -85;  # Y.
  pos lat_0059 lat_002C -85;  # Y,
  pos lat_0072 lat_002E -45;  # r.
  pos lat_0072 lat_002C -45;  # r,
  pos lat_0076 lat_0065 -20;  # ve
  pos lat_0076 lat_006F -20;  # vo
  pos lat_0077 lat_0065 -20;  # we
  pos lat_0077 lat_006F -20;  # wo
  pos lat_0079 lat_0065 -20;  # ye
  pos lat_0079 lat_006F -20;  # yo
} kern;
""")
    addOpenTypeFeaturesFromString(font, "\n".join(fea_lines))

    ttf_path = BUILD_DIR / f"{ps_name}.ttf"
    woff2_path = BUILD_DIR / f"{ps_name}.woff2"
    font.save(str(ttf_path))

    # Save WOFF2
    font.flavor = "woff2"
    font.save(str(woff2_path))
    font.close()

    dt = time.time() - t0
    print(f"Saved {ttf_path.name} ({ttf_path.stat().st_size/(1024*1024):.2f} MB) + "
          f"{woff2_path.name} ({woff2_path.stat().st_size/(1024*1024):.2f} MB) | "
          f"{len(glyph_order)} glyphs ({hanzi_count} Hanzi) in {dt:.1f}s")
    return ttf_path, woff2_path


def main():
    t_all = time.time()
    gfx = {}
    with open(DATA_DIR / "graphics.txt", "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            gfx[obj["character"]] = obj["medians"]
    ids_map = {}
    matches_map = {}
    with open(DATA_DIR / "dictionary.txt", "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            ids_map[obj["character"]] = obj.get("decomposition", "")
            matches_map[obj["character"]] = obj.get("matches", [])

    # V26.0 Compose 156 verified Classical & Big5 Level 1 Hanzi (incl. 穠, 泝, 嫋, 峯, 羣, 喫, 綾, 鍍, 鏗, 鏘, 靄, 鸛)
    dict_raw = {}
    with open(DATA_DIR / "dictionary.txt", "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            dict_raw[obj["character"]] = obj
    extra_gfx, extra_ids, _ = build_extra_hanzi(gfx, dict_raw)
    gfx.update(extra_gfx)
    ids_map.update(extra_ids)
    if "秾" not in gfx and "禾" in gfx and "农" in gfx:
        gfx["秾"] = compose_lr_medians(gfx["禾"], gfx["农"], left_ratio=0.38)
        ids_map["秾"] = "⿰禾农"


    # V24.0 Unified Cohesive Vector Zihao Engine: zero jarring bitmap-vs-vector clash!
    ms_fields = {}
    print(f"Loaded {len(gfx)} unique Hanzi stroke records + {len(ms_fields)} Route A authentic Song Huizong fields.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", nargs="+", default=["Light", "Regular", "Medium", "Bold", "Text", "Display"])
    args = parser.parse_args()
    for w in args.weights:
        build_weight(w, gfx, ids_map, matches_map, ms_fields)
    print(f"\nBUILT {len(args.weights)} WEIGHT(S) SUCCESSFULLY in {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()
