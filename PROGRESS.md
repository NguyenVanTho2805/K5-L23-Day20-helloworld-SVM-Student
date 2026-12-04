# Day 20 progress · team HELLOWORLD

Status: 2026-12-04, 16:00 ICT. Lab not finished yet.

## Done

- **Clip assignment.** `submission/session.md` was generated with `svmlab.session assign --team helloworld --code <mã phiên> --pool data/pool.txt`, where `data/pool.txt` holds the 30 clip ids of the coach's `clip_metadata.csv`. Overlap clip_086; private clip_024, clip_126, clip_158, clip_164, clip_224, clip_357; stretch clip_198, clip_354.
- **Clips.** The coach shared the clip metadata only, so the 9 assigned clips were cut from the CC BY 3.0 sources and start times listed in that CSV, with the lab's own cut command (10 s, 5 fps, 1280 px, no audio). Script: `code/get_clips.py`. Every clip checked at 50 frames. Clips stay on the local machine (`data/` is git-ignored).
- **Guideline v0 (draft).** `submission/guideline_v0.md`: classes lane, road_curb, traffic_light, traffic_sign; rules R-TRK-01..04 and R-LIGHT-01; open cases in section 3. Still to export as `guideline_v0.pdf`.
- **Pre-label source.** Lane and drivable model, COCO detector and Cityscapes segmenter run per frame, joined into tracks with `code/labtool.py propose`. On clip_158 most boxes it calls traffic lights are street lamps and tail lights; it draws no road_curb.
- **CVAT (local, v2.82.0).** Project HELLOWORLD-Day20 with the Road v2.0 labels; tasks HELLOWORLD_clip_086_minh, HELLOWORLD_clip_086_hau, HELLOWORLD_clip_086_luong, HELLOWORLD_clip_024_minh, HELLOWORLD_clip_126_minh, HELLOWORLD_clip_158_hau, HELLOWORLD_clip_164_hau, HELLOWORLD_clip_224_luong, HELLOWORLD_clip_357_luong (50 frames each). A keyframe import followed by a CVAT for video 1.1 export returned the same geometry (≤ 0.01 px), attributes and occluded flags.
- **Tools.** `code/labtool.py` (keyframe specs, grid / sheet / strip renders, CVAT video XML, check with `svmlab.check_tracks`); `code/cvat_queue.py` (one sign-in, then task creation, import and export on local CVAT).

## Left, in lab order

1. Round 1 labels: overlap clip_086 by minh, hau and luong independently; private clips minh 024 and 126, hau 158 and 164, luong 224 and 357. Started, not finished.
2. Task 2 on clip_158: model XML and reviewed XML into `submission/prelabel/` (exactly two files), then `prelabel_acceptance` → `submission/prelabel_report.md`.
3. Export v0 of the overlap clip → `submission/cvat_export/v0/HELLOWORLD_clip_086_<alias>.xml`; IAA v0.
4. Triage A/B/C, `edge_cases.csv` (≥ 5 cases), ≥ 3 CRs in `cr_ids.txt` or `cr_form.csv` with ≥ 1 approved, `guideline_v1` and `changelog.md`.
5. Round 2: v1 of the overlap clip with the same aliases, final v1 of the 6 private clips, team-gold task → `cvat_export/v1/`; `iaa_report.md` with `iaa_video ... --v1 ...` and the Phân tích bất đồng section.
6. QC: `qc2_sheet.csv` (≥ 60 labels over the 7 required clips), `gold_compare` → `gold_report.md`, `decision.md` matching it.
7. `clip_metadata.csv` (source, licence and how these clips were cut and handled), `guideline_v0.pdf`, `guideline_v1.pdf`, `present.pdf` (5 slides), `exit_ticket_retro.md`, `TEAM.md`.
8. `cvat_video scrub submission`, `session verify --submission`, commit, push, LMS link.
