"""Day 20 labelling toolkit: keyframe specs -> dense tracks -> CVAT for video 1.1 XML.

A *spec* is one annotator's labels for one clip, as JSON:

{
  "clip": "clip_086", "annotator": "minh", "round": "v0",
  "tracks": [
    {"tid": 1, "label": "lane",
     "attrs": {"position": "R1", "style": "dashed", "color": "white", "kind": "single"},
     "first": 0, "last": 49,                 # first and last frame the element is labelled (inclusive)
     "keys": {"0": [[x, y], ...], "20": [[x, y], ...], "49": [[x, y], ...]},
     "hidden": [[20, 22]],                   # optional: frames inside first..last with no shape (outside)
     "occluded": [[12, 14]],                 # optional: frames with occluded = 1
     "color_changes": {"0": "red", "8": "green"},   # traffic_light only: the mutable colour
     "note": "free text"}
  ]
}

Boxes (traffic_light, traffic_sign) use a 4-number key [xtl, ytl, xbr, ybr]; polylines (lane, road_curb)
use a list of [x, y] points ordered near -> far (bottom of the image first).
Between two keys the geometry is interpolated linearly, point by point, the way CVAT interpolates a
track between keyframes; after the last key of a visible stretch the shape is held.
A key is required at `first` and at the first frame after every hidden range.

Commands (run from anywhere with the system Python):
  labtool.py grid  CLIP FRAME [--spec S] [--zoom x0,y0,x1,y1] [--scale K] [--out PNG]
  labtool.py sheet SPEC [--frames 0,10,20,30,40,49] [--out PNG]
  labtool.py strip SPEC TID [--every 2] [--out PNG]
  labtool.py snap  SPEC TID [--mode paint|edge] [--radius 10] [--apply]
  labtool.py check SPEC
  labtool.py xml   SPEC --out XML [--all-keyframes] [--task-name NAME] [--task-id N]
  labtool.py propose CLIP --out SPEC [--annotator NAME]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

import cv2
import numpy as np

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "data"
FRAMES = ROOT / "work" / "frames"
RENDERS = ROOT / "work" / "renders"
PROPOSALS = ROOT / "work" / "proposals"
sys.path.insert(0, str(REPO))
from svmlab import taxonomy  # noqa: E402

N_FRAMES, W, H = 50, 1280, 720
CHOSEN = ("lane", "road_curb", "traffic_light", "traffic_sign")
BGR = {"lane": (0, 212, 255), "road_curb": (14, 127, 255), "traffic_light": (40, 39, 214),
       "traffic_sign": (180, 119, 31)}
BOX_LABELS = {"traffic_light", "traffic_sign"}


# ---------------------------------------------------------------- spec helpers
def load_spec(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_spec(spec: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")


def read_frame(clip: str, f: int) -> np.ndarray:
    p = FRAMES / clip / f"f{f:02d}.jpg"
    img = cv2.imread(str(p))
    if img is None:
        raise SystemExit(f"no frame {p}")
    return img


def _ranges(spec_ranges) -> list[tuple[int, int]]:
    return [(int(a), int(b)) for a, b in (spec_ranges or [])]


def in_ranges(f: int, ranges) -> bool:
    return any(a <= f <= b for a, b in _ranges(ranges))


def is_box(track: dict) -> bool:
    return track["label"] in BOX_LABELS


def arc_resample(pts, n: int) -> list[list[float]]:
    """Resample an open polyline to n points evenly spaced along its length."""
    p = np.asarray(pts, dtype=float).reshape(-1, 2)
    if len(p) == n:
        return p.tolist()
    seg = np.hypot(*np.diff(p, axis=0).T)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    if cum[-1] == 0:
        return np.repeat(p[:1], n, axis=0).tolist()
    t = np.linspace(0, cum[-1], n)
    return np.stack([np.interp(t, cum, p[:, 0]), np.interp(t, cum, p[:, 1])], axis=1).tolist()


def key_frames(track: dict) -> list[int]:
    return sorted(int(k) for k in track.get("keys", {}))


def n_points(track: dict) -> int:
    return max(len(v) for v in track["keys"].values()) if not is_box(track) else 2


def visible_frames(track: dict) -> list[int]:
    hid = track.get("hidden", [])
    return [f for f in range(int(track["first"]), int(track["last"]) + 1) if not in_ranges(f, hid)]


def segments(track: dict) -> list[tuple[int, int]]:
    """Maximal runs of visible frames."""
    out, run = [], []
    for f in visible_frames(track):
        if run and f != run[-1] + 1:
            out.append((run[0], run[-1]))
            run = []
        run.append(f)
    if run:
        out.append((run[0], run[-1]))
    return out


def dense(track: dict) -> dict[int, list[list[float]]]:
    """frame -> geometry ([[x, y], ...] for polylines, [[xtl, ytl], [xbr, ybr]] for boxes)."""
    keys = {int(k): v for k, v in track["keys"].items()}
    npts = n_points(track)

    def norm(v):
        if is_box(track):
            x1, y1, x2, y2 = (float(t) for t in v)
            return [[min(x1, x2), min(y1, y2)], [max(x1, x2), max(y1, y2)]]
        return arc_resample(v, npts)

    out: dict[int, list[list[float]]] = {}
    for a, b in segments(track):
        ks = sorted(k for k in keys if a <= k <= b)
        if not ks:
            continue
        for f in range(a, b + 1):
            prev = max((k for k in ks if k <= f), default=None)
            nxt = min((k for k in ks if k >= f), default=None)
            if prev is None:            # before the first key of the stretch: hold the first key
                g = norm(keys[nxt])
            elif nxt is None or nxt == prev:
                g = norm(keys[prev])
            else:
                g0, g1 = np.asarray(norm(keys[prev])), np.asarray(norm(keys[nxt]))
                t = (f - prev) / (nxt - prev)
                g = (g0 + (g1 - g0) * t).tolist()
            out[f] = [[round(x, 2), round(y, 2)] for x, y in g]
    return out


def attrs_at(track: dict, f: int) -> dict[str, str]:
    a = dict(track.get("attrs", {}))
    if track["label"] == "traffic_light":
        changes = {int(k): v for k, v in (track.get("color_changes") or {}).items()}
        past = [k for k in changes if k <= f]
        if past:
            a["color"] = changes[max(past)]
    return a


# ---------------------------------------------------------------- validation
def validate(spec: dict) -> list[str]:
    errs: list[str] = []
    labels = taxonomy.LABELS
    seen = set()
    for t in spec.get("tracks", []):
        tid = t.get("tid")
        name = f"track {tid} ({t.get('label')})"
        if tid in seen:
            errs.append(f"{name}: duplicate tid")
        seen.add(tid)
        if t.get("label") not in CHOSEN:
            errs.append(f"{name}: label not among the four chosen classes {CHOSEN}")
            continue
        spec_attrs = labels[t["label"]]["attributes"]
        for an_, (values, _mutable) in spec_attrs.items():
            if an_ == "color" and t["label"] == "traffic_light":
                continue
            v = (t.get("attrs") or {}).get(an_)
            if v not in values:
                errs.append(f"{name}: attribute {an_}={v!r} not in {values}")
        if t["label"] == "traffic_light":
            ch = t.get("color_changes") or {}
            if not ch:
                errs.append(f"{name}: traffic_light needs color_changes with at least the first frame")
            for k, v in ch.items():
                if v not in spec_attrs["color"][0]:
                    errs.append(f"{name}: color {v!r} at frame {k} not allowed")
            if ch and min(int(k) for k in ch) > int(t.get("first", 0)):
                errs.append(f"{name}: color_changes must start at or before first={t.get('first')}")
        elif t.get("color_changes"):
            errs.append(f"{name}: only traffic_light may change an attribute over time (R-LIGHT-01)")
        first, last = int(t.get("first", -1)), int(t.get("last", -1))
        if not (0 <= first <= last < N_FRAMES):
            errs.append(f"{name}: first/last out of range: {first}..{last}")
            continue
        ks = key_frames(t)
        if not ks:
            errs.append(f"{name}: no keys")
            continue
        for a, _b in segments(t):
            if a not in ks:
                errs.append(f"{name}: needs a key at frame {a} (start of a visible stretch)")
        for k in ks:
            v = t["keys"][str(k)]
            if is_box(t):
                if len(v) != 4:
                    errs.append(f"{name}: key {k} must be [xtl, ytl, xbr, ybr]")
                    continue
                x1, y1, x2, y2 = v
                if not (0 <= min(x1, x2) and max(x1, x2) <= W and 0 <= min(y1, y2) and max(y1, y2) <= H):
                    errs.append(f"{name}: key {k} box outside the image")
                if abs(x2 - x1) < 2 or abs(y2 - y1) < 2:
                    errs.append(f"{name}: key {k} box too small")
            else:
                if len(v) < 2:
                    errs.append(f"{name}: key {k} polyline needs at least 2 points")
                    continue
                for x, y in v:
                    if not (0 <= x <= W and 0 <= y <= H):
                        errs.append(f"{name}: key {k} point ({x}, {y}) outside the image")
                        break
                if v[0][1] < v[-1][1] - 1:
                    errs.append(f"{name}: key {k} runs far -> near; order points near (bottom) -> far")
        for a, b in _ranges(t.get("occluded")) + _ranges(t.get("hidden")):
            if not (first <= a <= b <= last):
                errs.append(f"{name}: range {a}..{b} outside first..last")
        if not is_box(t) and len({len(v) for v in t["keys"].values()}) > 1:
            errs.append(f"{name}: keys have different point counts ({sorted({len(v) for v in t['keys'].values()})});"
                        " keep the counts equal so interpolation follows the shape you drew")
    for pos in ("L1", "R1", "L2", "R2"):
        cover: dict[int, list] = {}
        for t in spec.get("tracks", []):
            if t.get("label") == "lane" and (t.get("attrs") or {}).get("position") == pos:
                for f in visible_frames(t):
                    cover.setdefault(f, []).append(t["tid"])
        clash = {f: v for f, v in cover.items() if len(v) > 1}
        if clash:
            f0 = min(clash)
            errs.append(f"lane position {pos} used by tracks {clash[f0]} at the same frame {f0} ({len(clash)} frames)")
    return errs


# ---------------------------------------------------------------- XML
def _pts(g) -> str:
    return ";".join(f"{x:.2f},{y:.2f}" for x, y in g)


def _shape_xml(track: dict, f: int, g, keyframe: bool, outside: bool, occluded: bool) -> str:
    attrs = attrs_at(track, f)
    inner = "".join(f'\n      <attribute name="{escape(k)}">{escape(str(v))}</attribute>' for k, v in attrs.items())
    common = f'frame="{f}" outside="{int(outside)}" occluded="{int(occluded)}" keyframe="{int(keyframe)}"'
    if is_box(track):
        (x1, y1), (x2, y2) = g
        return (f'    <box {common} xtl="{x1:.2f}" ytl="{y1:.2f}" xbr="{x2:.2f}" ybr="{y2:.2f}" z_order="0">'
                f'{inner}\n    </box>')
    return f'    <polyline {common} points="{_pts(g)}" z_order="0">{inner}\n    </polyline>'


def track_keyframes(track: dict, all_keyframes: bool) -> list[int]:
    """Frames that need an explicit keyframe so CVAT reproduces this track exactly."""
    vis = visible_frames(track)
    if all_keyframes:
        return vis
    need = set(k for k in key_frames(track) if k in vis)
    for a, _b in segments(track):
        need.add(a)
    ch = {int(k) for k in (track.get("color_changes") or {})}
    need |= {k for k in ch if k in vis}
    for a, b in _ranges(track.get("occluded")):
        need |= {x for x in (a, b + 1) if x in vis}
    return sorted(need)


def to_xml(spec: dict, all_keyframes: bool = False, task_name: str | None = None,
           task_id: int | None = None) -> str:
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<annotations>", "  <version>1.1</version>"]
    if task_name is not None:  # a minimal CVAT-like meta block, only for local checks with svmlab
        lines += ["  <meta>", "    <task>", f"      <id>{task_id or 0}</id>", f"      <name>{escape(task_name)}</name>",
                  f"      <size>{N_FRAMES}</size>", "      <mode>interpolation</mode>",
                  f"      <original_size><width>{W}</width><height>{H}</height></original_size>",
                  f"      <source>{escape(spec['clip'])}.mp4</source>", "    </task>", "  </meta>"]
    for i, t in enumerate(sorted(spec["tracks"], key=lambda t: t["tid"])):
        geo = dense(t)
        kfs = set(track_keyframes(t, all_keyframes))
        lines.append(f'  <track id="{i}" label="{t["label"]}" source="manual">')
        for f in range(int(t["first"]), int(t["last"]) + 2):
            if f in geo:  # every visible frame is written, the way a CVAT for video 1.1 export lists them
                lines.append(_shape_xml(t, f, geo[f], f in kfs, False, in_ranges(f, t.get("occluded"))))
            elif f not in geo and f < N_FRAMES and (f - 1) in geo:
                # first hidden frame after a visible one, or the frame after `last`: close the track
                lines.append(_shape_xml(t, f, geo[f - 1], True, True, False))
        lines.append("  </track>")
    lines.append("</annotations>")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- rendering
def draw_track(img, t: dict, f: int, g, scale: float = 1.0, ox: float = 0, oy: float = 0, thick: int = 2,
               label: bool = True) -> None:
    c = BGR[t["label"]]
    occ = in_ranges(f, t.get("occluded"))

    def P(x, y):
        return int(round((x - ox) * scale)), int(round((y - oy) * scale))

    if is_box(t):
        (x1, y1), (x2, y2) = g
        cv2.rectangle(img, P(x1, y1), P(x2, y2), c, thick, cv2.LINE_AA)
        anchor = P(x1, y1)
        anchor = (anchor[0], max(12, anchor[1] - 4))
    else:
        pts = np.array([P(x, y) for x, y in g], np.int32)
        if occ:
            for a, b in zip(pts[:-1], pts[1:]):
                n = max(2, int(np.hypot(*(b - a)) // 8))
                for k in range(0, n, 2):
                    p0 = a + (b - a) * k / n
                    p1 = a + (b - a) * min(k + 1, n) / n
                    cv2.line(img, tuple(p0.astype(int)), tuple(p1.astype(int)), c, thick, cv2.LINE_AA)
        else:
            cv2.polylines(img, [pts], False, c, thick, cv2.LINE_AA)
        for p in pts:
            cv2.circle(img, tuple(int(v) for v in p), max(2, thick), c, -1, cv2.LINE_AA)
        anchor = (int(pts[0][0]) + 4, int(pts[0][1]) - 6)
    if label:
        a = attrs_at(t, f)
        short = {"lane": "L", "road_curb": "C", "traffic_light": "TL", "traffic_sign": "S"}[t["label"]]
        extra = ""
        if t["label"] == "lane":
            extra = f" {a.get('position')}/{a.get('style', '')[:4]}/{a.get('color', '')[:3]}"
        elif t["label"] == "traffic_light":
            extra = f" {a.get('color')}"
        elif t["label"] == "traffic_sign":
            extra = f" {a.get('group', '')[:5]}"
        txt = f"#{t['tid']} {short}{extra}{' occ' if occ else ''}"
        cv2.putText(img, txt, anchor, cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(img, txt, anchor, cv2.FONT_HERSHEY_SIMPLEX, 0.45, c, 1, cv2.LINE_AA)


def overlay(spec: dict | None, clip: str, f: int, scale: float = 1.0, ox: float = 0, oy: float = 0,
            img=None, only_tid=None, thick: int = 2):
    if img is None:
        img = read_frame(clip, f)
    if spec:
        for t in spec["tracks"]:
            if only_tid is not None and t["tid"] != only_tid:
                continue
            g = dense(t).get(f)
            if g is not None:
                draw_track(img, t, f, g, scale, ox, oy, thick)
    return img


def grid_image(clip: str, f: int, spec=None, zoom=None, scale: float = 1.0, step: int | None = None):
    img = read_frame(clip, f)
    x0, y0, x1, y1 = (0, 0, W, H) if zoom is None else zoom
    crop = img[y0:y1, x0:x1]
    out = cv2.resize(crop, (int((x1 - x0) * scale), int((y1 - y0) * scale)), interpolation=cv2.INTER_CUBIC)
    if step is None:
        step = 50 if zoom is None else (10 if (x1 - x0) <= 200 else 25)
    for gx in range((x0 // step + 1) * step, x1, step):
        X = int((gx - x0) * scale)
        strong = gx % (step * 2) == 0
        cv2.line(out, (X, 0), (X, out.shape[0]), (255, 255, 255) if strong else (150, 150, 150), 1)
        if strong:
            cv2.putText(out, str(gx), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 2)
            cv2.putText(out, str(gx), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = int((gy - y0) * scale)
        strong = gy % (step * 2) == 0
        cv2.line(out, (0, Y), (out.shape[1], Y), (255, 255, 255) if strong else (150, 150, 150), 1)
        if strong:
            cv2.putText(out, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 2)
            cv2.putText(out, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
    if spec:
        overlay(spec, clip, f, scale, x0, y0, img=out)
    cv2.putText(out, f"{clip} f{f}", (8, out.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3)
    cv2.putText(out, f"{clip} f{f}", (8, out.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    return out


def sheet_image(spec: dict, frames: list[int]):
    tiles = []
    for f in frames:
        img = overlay(spec, spec["clip"], f, thick=3)
        t = cv2.resize(img, (640, 360), interpolation=cv2.INTER_AREA)
        cv2.putText(t, f"f{f}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
        cv2.putText(t, f"f{f}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        tiles.append(t)
    while len(tiles) % 2:
        tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)])


def strip_image(spec: dict, tid: int, every: int = 2):
    t = next(x for x in spec["tracks"] if x["tid"] == tid)
    geo = dense(t)
    kf = set(key_frames(t))
    frames = [f for f in range(N_FRAMES) if f % every == 0 or f in kf]
    tiles = []
    for f in frames:
        img = read_frame(spec["clip"], f)
        if f in geo:
            if is_box(t):
                (x1, y1), (x2, y2) = geo[f]
                cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                half = max(x2 - x1, y2 - y1) * 1.6 + 12
                X0, Y0 = int(max(0, cx - half)), int(max(0, cy - half))
                X1, Y1 = int(min(W, cx + half)), int(min(H, cy + half))
                crop = img[Y0:Y1, X0:X1].copy()
                sc = 160 / max(1, (Y1 - Y0))
                crop = cv2.resize(crop, (max(1, int((X1 - X0) * sc)), 160), interpolation=cv2.INTER_CUBIC)
                draw_track(crop, t, f, geo[f], sc, X0, Y0, 1, label=False)
                tile = crop
            else:
                tile = cv2.resize(overlay(spec, spec["clip"], f, only_tid=tid, thick=3), (320, 180))
        else:
            tile = np.zeros((160, 160, 3) if is_box(t) else (180, 320, 3), np.uint8)
        a = attrs_at(t, f)
        tag = f"f{f}{'*' if f in kf else ''}"
        if t["label"] == "traffic_light" and f in geo:
            tag += " " + a.get("color", "")
        if in_ranges(f, t.get("occluded")):
            tag += " occ"
        cv2.putText(tile, tag, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3)
        cv2.putText(tile, tag, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        tiles.append(tile)
    hmax = max(x.shape[0] for x in tiles)
    tiles = [cv2.copyMakeBorder(x, 0, hmax - x.shape[0], 0, 4, cv2.BORDER_CONSTANT) for x in tiles]
    per_row = 6 if is_box(t) else 4
    rows = [np.hstack(tiles[i:i + per_row]) for i in range(0, len(tiles), per_row)]
    wmax = max(r.shape[1] for r in rows)
    rows = [cv2.copyMakeBorder(r, 0, 4, 0, wmax - r.shape[1], cv2.BORDER_CONSTANT) for r in rows]
    return np.vstack(rows)


# ---------------------------------------------------------------- snapping helper
def snap_points(clip: str, f: int, pts, mode: str = "paint", radius: int = 10):
    """Move each point horizontally to the paint centre (or the strongest edge) within +-radius px.

    Returns (new_points, shifts). A point is left alone when the evidence is weak.
    """
    img = read_frame(clip, f)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(float)
    L = cv2.GaussianBlur(lab[:, :, 0], (5, 5), 0)
    out, shifts = [], []
    for x, y in pts:
        xi, yi = int(round(x)), int(round(y))
        if not (radius + 7 < xi < W - radius - 8 and 2 < yi < H - 3):
            out.append([x, y]); shifts.append(0.0); continue
        row = L[yi - 2:yi + 3, xi - radius - 6:xi + radius + 7].mean(axis=0)
        if mode == "paint":
            base = np.convolve(row, np.ones(9) / 9, mode="same")
            score = row - np.maximum(base, np.minimum(row[:6].mean(), row[-6:].mean()))
            core = score[6:-6]
            k = int(np.argmax(core))
            ok = core[k] > 6
        else:
            g = np.abs(np.gradient(row))[6:-6]
            k = int(np.argmax(g))
            ok = g[k] > 4
        if ok:
            nx = xi - radius + k
            shifts.append(float(nx - x)); out.append([float(nx), y])
        else:
            shifts.append(0.0); out.append([x, y])
    return out, shifts


# ---------------------------------------------------------------- proposals -> starting spec
def iou(a, b) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    iw, ih = max(0, min(ax2, bx2) - max(ax1, bx1)), max(0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    u = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / u if u > 0 else 0.0


def propose(clip: str, annotator: str = "model") -> dict:
    rows = json.loads((PROPOSALS / f"{clip}_rows.json").read_text(encoding="utf-8"))["rows"]
    per_frame: dict[int, list] = {}
    for r in rows:
        f = int(Path(r["frame"]).stem.lstrip("f"))
        if r["label"] in CHOSEN:
            per_frame.setdefault(f, []).append(r)
    tracks, live, tid = [], [], 1
    for f in range(N_FRAMES):
        boxes = []
        for r in per_frame.get(f, []):
            if r["label"] not in BOX_LABELS:
                continue
            p = np.asarray(r["points"], float).reshape(-1)
            boxes.append((r, [float(min(p[0], p[2])), float(min(p[1], p[3])),
                              float(max(p[0], p[2])), float(max(p[1], p[3]))]))
        used = set()
        for tr in sorted(live, key=lambda t: -t["_last"]):
            best, bi = 0.0, None
            for i, (r, b) in enumerate(boxes):
                if i in used or r["label"] != tr["label"]:
                    continue
                v = iou(tr["_box"], b)
                if v > best:
                    best, bi = v, i
            if bi is not None and best >= 0.25 and f - tr["_last"] <= 3:
                used.add(bi)
                r, b = boxes[bi]
                tr["_dense"][f] = b; tr["_box"] = b; tr["_last"] = f
                if tr["label"] == "traffic_light":
                    tr["_colors"][f] = r["attrs"].get("color", "unknown")
        for i, (r, b) in enumerate(boxes):
            if i not in used:
                tr = {"label": r["label"], "_dense": {f: b}, "_box": b, "_last": f, "_colors": {}}
                if r["label"] == "traffic_light":
                    tr["_colors"][f] = r["attrs"].get("color", "unknown")
                live.append(tr)
    for tr in live:
        fs = sorted(tr["_dense"])
        if len(fs) < 3:
            continue
        t = {"tid": tid, "label": tr["label"], "first": fs[0], "last": fs[-1], "keys": {}, "note": "model"}
        tid += 1
        for f in range(fs[0], fs[-1] + 1):
            src = max(k for k in fs if k <= f)
            t["keys"][str(f)] = [round(v, 1) for v in tr["_dense"][src]]
        if tr["label"] == "traffic_light":
            t["attrs"] = {"type": "vehicle"}
            ch, prev = {}, None
            for f in range(fs[0], fs[-1] + 1):
                c = tr["_colors"].get(f, prev)
                if c != prev:
                    ch[str(f)] = c or "unknown"
                prev = c
            t["color_changes"] = ch
        else:
            t["attrs"] = {"group": "other"}
        tracks.append(t)
    lanes_live = []
    for f in range(N_FRAMES):
        cand = []
        for r in per_frame.get(f, []):
            if r["label"] != "lane":
                continue
            p = np.asarray(r["points"], float).reshape(-1, 2)
            p = p[np.argsort(-p[:, 1])]
            ys = p[:, 1]
            if ys.max() - ys.min() < 20:
                continue
            xr = float(np.interp(620, ys[::-1], p[::-1, 0]))
            cand.append((r, p, xr))
        used = set()
        for tr in lanes_live:
            best, bi = 1e9, None
            for i, (r, p, xr) in enumerate(cand):
                if i not in used and abs(xr - tr["_x"]) < best:
                    best, bi = abs(xr - tr["_x"]), i
            if bi is not None and best < 45 and f - tr["_last"] <= 3:
                used.add(bi)
                r, p, xr = cand[bi]
                tr["_dense"][f] = p; tr["_x"] = xr; tr["_last"] = f
        for i, (r, p, xr) in enumerate(cand):
            if i not in used:
                lanes_live.append({"_dense": {f: p}, "_x": xr, "_last": f, "_attrs": r["attrs"]})
    for tr in lanes_live:
        fs = sorted(tr["_dense"])
        if len(fs) < 5:
            continue
        a = tr["_attrs"]
        t = {"tid": tid, "label": "lane", "first": fs[0], "last": fs[-1], "keys": {},
             "attrs": {"position": a.get("position", "other"), "style": a.get("style", "solid"),
                       "color": a.get("color") if a.get("color") in ("white", "yellow", "other") else "other",
                       "kind": "single"}, "note": "model"}
        tid += 1
        for f in range(fs[0], fs[-1] + 1):
            src = max(k for k in fs if k <= f)
            t["keys"][str(f)] = [[round(x, 1), round(y, 1)] for x, y in arc_resample(tr["_dense"][src], 6)]
        tracks.append(t)
    return {"clip": clip, "annotator": annotator, "round": "model", "tracks": tracks}


# ---------------------------------------------------------------- CLI
def _out(path: str | None, default: Path) -> Path:
    p = Path(path) if path else default
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("grid"); g.add_argument("clip"); g.add_argument("frame", type=int)
    g.add_argument("--spec"); g.add_argument("--zoom"); g.add_argument("--scale", type=float, default=1.0)
    g.add_argument("--step", type=int); g.add_argument("--out")
    s = sub.add_parser("sheet"); s.add_argument("spec"); s.add_argument("--frames", default="0,10,20,30,40,49")
    s.add_argument("--out")
    st = sub.add_parser("strip"); st.add_argument("spec"); st.add_argument("tid", type=int)
    st.add_argument("--every", type=int, default=2); st.add_argument("--out")
    sn = sub.add_parser("snap"); sn.add_argument("spec"); sn.add_argument("tid", type=int)
    sn.add_argument("--mode", choices=["paint", "edge"], default="paint")
    sn.add_argument("--radius", type=int, default=10); sn.add_argument("--apply", action="store_true")
    c = sub.add_parser("check"); c.add_argument("spec")
    x = sub.add_parser("xml"); x.add_argument("spec"); x.add_argument("--out", required=True)
    x.add_argument("--all-keyframes", action="store_true"); x.add_argument("--task-name")
    x.add_argument("--task-id", type=int)
    p = sub.add_parser("propose"); p.add_argument("clip"); p.add_argument("--out", required=True)
    p.add_argument("--annotator", default="model")
    a = ap.parse_args(argv)

    if a.cmd == "grid":
        spec = load_spec(a.spec) if a.spec else None
        zoom = tuple(int(v) for v in a.zoom.split(",")) if a.zoom else None
        img = grid_image(a.clip, a.frame, spec, zoom, a.scale, a.step)
        z = f"_z{'_'.join(a.zoom.split(','))}" if a.zoom else ""
        out = _out(a.out, RENDERS / (spec.get("annotator", "x") if spec else "grids") / f"{a.clip}_f{a.frame:02d}{z}.png")
        cv2.imwrite(str(out), img); print(out)
    elif a.cmd == "sheet":
        spec = load_spec(a.spec)
        frames = [int(v) for v in a.frames.split(",")]
        out = _out(a.out, RENDERS / spec.get("annotator", "x") / f"{Path(a.spec).stem}_sheet.jpg")
        cv2.imwrite(str(out), sheet_image(spec, frames), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out)
    elif a.cmd == "strip":
        spec = load_spec(a.spec)
        out = _out(a.out, RENDERS / spec.get("annotator", "x") / f"{Path(a.spec).stem}_t{a.tid}_strip.jpg")
        cv2.imwrite(str(out), strip_image(spec, a.tid, a.every), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out)
    elif a.cmd == "snap":
        spec = load_spec(a.spec)
        t = next(x for x in spec["tracks"] if x["tid"] == a.tid)
        if is_box(t):
            raise SystemExit("snap works on polylines only")
        for k in key_frames(t):
            new, sh = snap_points(spec["clip"], k, t["keys"][str(k)], a.mode, a.radius)
            print(f"key f{k}: shifts {[round(v, 1) for v in sh]}")
            if a.apply:
                t["keys"][str(k)] = [[round(x, 1), round(y, 1)] for x, y in new]
        if a.apply:
            save_spec(spec, a.spec); print("saved")
    elif a.cmd == "check":
        spec = load_spec(a.spec)
        errs = validate(spec)
        for e in errs:
            print("[SAI]", e)
        n_tf = sum(len(dense(t)) for t in spec["tracks"])
        by: dict[str, int] = {}
        for t in spec["tracks"]:
            by[t["label"]] = by.get(t["label"], 0) + 1
        print(f"{len(spec['tracks'])} tracks {by}, {n_tf} track-frames")
        with tempfile.TemporaryDirectory() as d:
            xp = Path(d) / f"CHECK_{spec['clip']}_{spec.get('annotator', 'x')}.xml"
            xp.write_text(to_xml(spec, all_keyframes=True, task_name=xp.stem, task_id=1), encoding="utf-8")
            r = subprocess.run([sys.executable, "-m", "svmlab.check_tracks", str(xp)], cwd=str(REPO),
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               env={**os.environ, "PYTHONUTF8": "1"})
            print(r.stdout.strip()[-3000:])
            if r.returncode not in (0, 1):
                print(r.stderr[-1500:])
        return 1 if errs else 0
    elif a.cmd == "xml":
        spec = load_spec(a.spec)
        errs = validate(spec)
        if errs:
            for e in errs:
                print("[SAI]", e)
            return 1
        out = _out(a.out, Path(a.out))
        out.write_text(to_xml(spec, a.all_keyframes, a.task_name, a.task_id), encoding="utf-8"); print(out)
    elif a.cmd == "propose":
        spec = propose(a.clip, a.annotator)
        out = _out(a.out, Path(a.out))
        save_spec(spec, out)
        print(out, len(spec["tracks"]), "tracks:",
              {k: sum(1 for t in spec["tracks"] if t["label"] == k) for k in CHOSEN})
    return 0


if __name__ == "__main__":
    sys.exit(main())
