"""Fetch the assigned Day 20 clips from their CC BY sources and cut them to the lab spec.

Usage (from D:/AIA/day20):
    .tools/Scripts/python.exe work/get_clips.py clip_086 clip_024 ...

For each clip id:
  1. read its YouTube source and cut_start from clip_metadata.csv (the Coach's pool metadata);
  2. download ONLY a short section (cut_start .. cut_start + 11 s), video only, <= 1080p, into data/raw/;
  3. cut it with the lab's own command (svmlab.make_clips.cut_cmd: 10 s, fps=5, scale 1280, no audio,
     libx264 crf 20) into repo/data/clips/<clip>.mp4 (git-ignored);
  4. decode the result and check 50 frames, 1280 px wide, 5 fps;
  5. append a record (source, section, format, sizes, frame count, sha256) to work/get_clips_log.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent          # D:/AIA/day20
REPO = ROOT / "repo"
sys.path.insert(0, str(REPO))
from svmlab import make_clips  # noqa: E402

RAW = ROOT / "data" / "raw"
CLIPS = REPO / "data" / "clips"
LOG = ROOT / "work" / "get_clips_log.json"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SECTION_S = 11  # one second of margin past the 10 s clip


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return {"frames": 0, "width": 0, "height": 0, "fps": 0.0}
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    n = 0
    while True:
        ok, _ = cap.read()
        if not ok:
            break
        n += 1
    cap.release()
    return {"frames": n, "width": w, "height": h, "fps": round(fps, 3)}


def main(ids: list[str]) -> int:
    meta = {r["clip_id"]: r for r in csv.DictReader((ROOT / "clip_metadata.csv").open(encoding="utf-8-sig"))}
    RAW.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    bad = 0
    for cid in ids:
        row = meta[cid]
        m = re.search(r"https://youtu\.be/([\w-]+)\?t=(\d+)", row["source"])
        vid, start = m.group(1), int(row["cut_start"])
        assert int(m.group(2)) == start, f"{cid}: URL t= and cut_start disagree"
        url = f"https://www.youtube.com/watch?v={vid}"
        out_tmpl = str(RAW / f"{cid}_src.%(ext)s")
        dl = [sys.executable, "-m", "yt_dlp", "--ffmpeg-location", FFMPEG, "--no-playlist", "--no-part",
              "-f", "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]",
              "--download-sections", f"*{start}-{start + SECTION_S}", "--force-keyframes-at-cuts",
              "--print", "after_move:filepath", "--print", "format_id", "-o", out_tmpl, url]
        r = subprocess.run(dl, capture_output=True, text=True, encoding="utf-8", errors="replace")
        lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
        if r.returncode != 0 or not lines:
            print(f"[FAIL download] {cid}: {r.stderr[-600:]}")
            bad += 1
            continue
        fmt_id = lines[0] if not Path(lines[0]).exists() else "?"
        src = Path(lines[-1])
        out = CLIPS / f"{cid}.mp4"
        cmd = make_clips.cut_cmd(str(src), 0.0, str(out))
        cmd[0] = FFMPEG
        c = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if c.returncode != 0:
            print(f"[FAIL cut] {cid}: {c.stderr[-600:]}")
            bad += 1
            continue
        info = probe(out)
        ok = info["frames"] == 50 and info["width"] == 1280 and abs(info["fps"] - 5) < 0.01
        bad += not ok
        log[cid] = {"source_url": url, "video_id": vid, "cut_start_s": start, "section_s": [start, start + SECTION_S],
                    "format_id": fmt_id, "raw_file": src.name, "raw_bytes": src.stat().st_size,
                    "clip_file": out.name, "clip_bytes": out.stat().st_size, "clip_sha256": sha256(out),
                    "cut_cmd": " ".join(["ffmpeg", *cmd[1:]]), **info, "ok": ok}
        print(f"[{'OK' if ok else 'SAI'}] {cid}: fmt {fmt_id}, raw {src.stat().st_size / 1e6:.1f} MB -> "
              f"{info['frames']} frames {info['width']}x{info['height']} @ {info['fps']} fps, "
              f"{out.stat().st_size / 1e6:.2f} MB")
    LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
