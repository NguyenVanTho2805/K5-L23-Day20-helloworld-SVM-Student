"""Local CVAT helper for Day 20: one hidden-prompt login, then it works through job files.

Start it yourself in a terminal. The password prompt is yours: it is not echoed, not stored and
not written anywhere; the login token lives only in this process's memory.

    py D:\\AIA\\day20\\work\\lt\\cvat_queue.py serve --user <your CVAT username>

It then watches D:\\AIA\\day20\\work\\cvat_queue\\ for *.job.json files, runs each one and writes
<name>.done.json or <name>.err.json next to it (the job file is renamed to <name>.taken).
Stop it with Ctrl+C or by dropping a job {"op": "stop"}.

Jobs:
  {"op": "project", "name": "...", "labels_file": ".../cvat/labels.json"}
  {"op": "task", "name": "...", "project": "<project name>", "video": ".../clip_086.mp4"}
  {"op": "import", "task": "<task name>", "xml": ".../file.xml"}
  {"op": "export", "task": "<task name>", "out": ".../out.xml"}
  {"op": "list"}

Safety: only http://localhost:8080 is accepted; nothing is ever deleted; annotations are imported
only into tasks this helper created itself (their ids are kept in state.json), so no other project
or task on the server can be touched.
"""
from __future__ import annotations

import argparse
import getpass
import io
import json
import sys
import time
import zipfile
from pathlib import Path

import requests

HOST = "http://localhost:8080"
QUEUE = Path("D:/AIA/day20/work/cvat_queue")
STATE = QUEUE / "state.json"
RAW = Path("D:/AIA/day20/work/cvat_exports_raw")
JSON_ACCEPT = "application/vnd.cvat+json"
TASK_PREFIX = "HELLOWORLD_"


class Cvat:
    def __init__(self, token: str):
        self.s = requests.Session()
        self.s.headers.update({"Authorization": "Token " + token, "Accept": JSON_ACCEPT})

    def _check(self, r: requests.Response, what: str):
        if r.status_code >= 400:
            raise RuntimeError(f"{what}: HTTP {r.status_code}: {r.text[:500]}")
        return r

    def get(self, path, **kw):
        return self._check(self.s.get(HOST + path, timeout=120, **kw), "GET " + path)

    def post(self, path, **kw):
        return self._check(self.s.post(HOST + path, timeout=1800, **kw), "POST " + path)

    def wait(self, rq_id: str, what: str, timeout_s: int = 900) -> dict:
        t0 = time.time()
        while True:
            r = self.get(f"/api/requests/{rq_id}").json()
            st = r.get("status")
            if st == "finished":
                return r
            if st == "failed":
                raise RuntimeError(f"{what} failed: {r.get('message')}")
            if time.time() - t0 > timeout_s:
                raise RuntimeError(f"{what}: still {st} after {timeout_s} s")
            time.sleep(1.5)

    def find(self, kind: str, name: str) -> dict | None:
        res = self.get(f"/api/{kind}", params={"search": name, "page_size": 200}).json()
        hits = [x for x in res.get("results", []) if x.get("name") == name]
        return hits[0] if hits else None


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"created_tasks": {}, "created_projects": {}}


def save_state(st: dict) -> None:
    STATE.write_text(json.dumps(st, indent=1), encoding="utf-8")


def op_project(c: Cvat, job: dict, st: dict) -> dict:
    found = c.find("projects", job["name"])
    if found:
        return {"project_id": found["id"], "created": False}
    labels = json.loads(Path(job["labels_file"]).read_text(encoding="utf-8"))
    res = c.post("/api/projects", json={"name": job["name"], "labels": labels}).json()
    st["created_projects"][job["name"]] = res["id"]
    save_state(st)
    return {"project_id": res["id"], "created": True}


def op_task(c: Cvat, job: dict, st: dict) -> dict:
    name = job["name"]
    if not name.startswith(TASK_PREFIX):
        raise RuntimeError(f"task names must start with {TASK_PREFIX}")
    found = c.find("tasks", name)
    if found:
        return {"task_id": found["id"], "created": False, "size": found.get("size")}
    proj = c.find("projects", job["project"])
    if not proj:
        raise RuntimeError(f"project {job['project']!r} not found; run a project job first")
    task = c.post("/api/tasks", json={"name": name, "project_id": proj["id"]}).json()
    tid = task["id"]
    st["created_tasks"][name] = tid
    save_state(st)
    video = Path(job["video"])
    with video.open("rb") as fh:
        r = c.post(f"/api/tasks/{tid}/data/",
                   data={"image_quality": 95, "use_zip_chunks": "true", "use_cache": "true",
                         "sorting_method": "lexicographical"},
                   files={"client_files[0]": (video.name, fh, "video/mp4")}).json()
    if r.get("rq_id"):
        c.wait(r["rq_id"], f"data upload for task {tid}")
    info = c.get(f"/api/tasks/{tid}").json()
    jobs = c.get("/api/jobs", params={"task_id": tid, "page_size": 50}).json().get("results", [])
    return {"task_id": tid, "created": True, "size": info.get("size"), "job_ids": [j["id"] for j in jobs],
            "created_date": info.get("created_date")}


def _own_task(name: str, st: dict) -> int:
    tid = st["created_tasks"].get(name)
    if tid is None:
        raise RuntimeError(f"task {name!r} was not created by this helper; refusing to change it")
    return int(tid)


def op_import(c: Cvat, job: dict, st: dict) -> dict:
    tid = _own_task(job["task"], st)
    xml = Path(job["xml"])
    with xml.open("rb") as fh:
        r = c.post(f"/api/tasks/{tid}/annotations/", params={"format": "CVAT 1.1"},
                   files={"annotation_file": (xml.name, fh, "application/xml")})
    rq = r.json().get("rq_id") if r.content else None
    if rq:
        c.wait(rq, f"import into task {tid}")
    ann = c.get(f"/api/tasks/{tid}/annotations").json()
    return {"task_id": tid, "tracks": len(ann.get("tracks", [])), "shapes": len(ann.get("shapes", []))}


def op_export(c: Cvat, job: dict, st: dict) -> dict:
    found = c.find("tasks", job["task"])
    if not found:
        raise RuntimeError(f"task {job['task']!r} not found")
    tid = found["id"]
    r = c.post(f"/api/tasks/{tid}/dataset/export",
               params={"format": "CVAT for video 1.1", "save_images": "false"}).json()
    done = c.wait(r["rq_id"], f"export of task {tid}")
    url = done.get("result_url")
    if not url:
        raise RuntimeError("export finished without a result_url")
    if url.startswith("/"):
        url = HOST + url
    data = c._check(c.s.get(url, timeout=300), "download export").content
    RAW.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    (RAW / f"{job['task']}_{stamp}.zip").write_bytes(data)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        xml = z.read("annotations.xml")
    out = Path(job["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(xml)
    return {"task_id": tid, "out": str(out), "bytes": len(xml)}


def op_list(c: Cvat, job: dict, st: dict) -> dict:
    tasks = c.get("/api/tasks", params={"search": TASK_PREFIX, "page_size": 200}).json().get("results", [])
    return {"tasks": [{"id": t["id"], "name": t["name"], "size": t.get("size"), "created": t.get("created_date")}
                      for t in tasks], "state": st}


OPS = {"project": op_project, "task": op_task, "import": op_import, "export": op_export, "list": op_list}


def serve(user: str) -> int:
    QUEUE.mkdir(parents=True, exist_ok=True)
    pw = getpass.getpass(f"CVAT {user} password (not echoed, not stored): ")
    r = requests.post(HOST + "/api/auth/login", json={"username": user, "password": pw}, timeout=60)
    pw = None
    if r.status_code >= 400 or not r.json().get("key"):
        print(f"login failed: HTTP {r.status_code}")
        return 1
    c = Cvat(r.json()["key"])
    st = load_state()
    print(f"signed in to {HOST} as {user}; watching {QUEUE} (Ctrl+C to stop)", flush=True)
    while True:
        for jf in sorted(QUEUE.glob("*.job.json")):
            stem = jf.name[: -len(".job.json")]
            taken = jf.with_name(stem + ".taken")
            jf.replace(taken)
            try:
                job = json.loads(taken.read_text(encoding="utf-8"))
                if job.get("op") == "stop":
                    (QUEUE / f"{stem}.done.json").write_text('{"stopped": true}', encoding="utf-8")
                    print("stop job received", flush=True)
                    return 0
                res = OPS[job["op"]](c, job, st)
                (QUEUE / f"{stem}.done.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
                print(f"done {stem}: {json.dumps(res)[:160]}", flush=True)
            except Exception as e:  # report each failure in the job's own error file and keep serving
                (QUEUE / f"{stem}.err.json").write_text(json.dumps({"error": str(e)}, indent=1), encoding="utf-8")
                print(f"error {stem}: {e}", flush=True)
        time.sleep(1.0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--user", required=True)
    a = ap.parse_args()
    if a.cmd == "serve":
        try:
            return serve(a.user)
        except KeyboardInterrupt:
            print("stopped")
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
