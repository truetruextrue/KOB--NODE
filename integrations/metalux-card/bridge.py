"""Termux loopback UI and durable worker for the existing Metalux Actions workflow."""
import hashlib
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from cerebro_oraculo_v1 import ATIVAR_MALHA_VIVA

STATE = Path(os.environ.get("METALUX_CARD_STATE", str(ROOT.parent / "metalux-card-local")))
HOST = "127.0.0.1:3698"
ORIGIN = "http://" + HOST
REPO = "truetruextrue/KOB--NODE"
API = "repos/" + REPO + "/actions"
WORKFLOW = API + "/workflows/roda-viva-auto.yml"
CARD_SHA = "a3cf03942699d38ec629d1fb6280e9d947fe1fe5b696dd28ec92b3248a824c28"
CARD_URL = "https://raw.githubusercontent.com/truetruextrue/kobllux.online/main/nos/22-card-dialogo-hannah-metalux/index.html"
WAKE = threading.Event()


def db():
    con = sqlite3.connect(STATE / "queue.db", timeout=10)
    con.row_factory = sqlite3.Row
    return con


def gh(*args, body=None):
    result = subprocess.run(["gh", *args], input=body, capture_output=True, timeout=45)
    if result.returncode:
        detail = (result.stderr + result.stdout[:500]).decode(errors="replace").strip()
        detail = re.sub(r"https?://[^\s\"]+", "[URL]", detail)
        raise RuntimeError(detail[:750])
    return result.stdout


def api(path):
    return json.loads(gh("api", path))


def enqueue(data):
    text, parent = data["texto"], data["parent_sha256"]
    if not isinstance(text, str) or not text.strip() or len(text.encode()) > 8192:
        raise ValueError("Informe uma fala de até 8192 bytes.")
    if not isinstance(parent, str) or not re.fullmatch("[a-f0-9]{64}", parent):
        raise ValueError("Informe o SHA-256 completo do parent.")
    key = hashlib.sha256(text.encode()).hexdigest()
    with db() as con:
        con.execute("INSERT OR IGNORE INTO jobs (id,digest,text,parent,created,status) VALUES (?,?,?,?,?,?)",
                    (str(uuid.uuid4()), key, text, parent, datetime.now(timezone.utc).isoformat(), "fila"))
        row = con.execute("SELECT id FROM jobs WHERE digest=? AND parent=?", (key, parent)).fetchone()
    WAKE.set()
    return row["id"]


def request_for(job):
    return dict(schema="kobllux.metalux.request.v1", case_id=job["id"], window_id="dual-app",
                mix_mode="369", parent_sha256=job["parent"])


def update(job, **values):
    with db() as con:
        con.execute("UPDATE jobs SET " + ", ".join(k + "=?" for k in values) + " WHERE id=?",
                    [*values.values(), job["id"]])


def dispatch(job):
    update(job, status="aguardando", note="Aguardando identificação do run.")
    payload = dict(ref="main", inputs=dict(metalux_request=json.dumps(request_for(job))), return_run_details=True)
    # Persist intent first. A lost POST response must never trigger a second dispatch.
    args = ("api", "--method", "POST", WORKFLOW + "/dispatches", "--input", "-")
    try:
        raw = gh(*args, body=json.dumps(payload).encode())
    except RuntimeError as exc:
        if "422" not in str(exc) or "return_run_details" not in str(exc):
            raise
        del payload["return_run_details"]
        raw = gh(*args, body=json.dumps(payload).encode())
    if raw.strip():
        run_id = json.loads(raw).get("workflow_run_id")
        if run_id:
            update(job, run_id=int(run_id), note="Aguardando conclusão no GitHub.")


def reconcile(job):
    if job["run_id"]:
        runs = [api(API + "/runs/" + str(job["run_id"]))]
    else:
        date = job["created"][:10]
        runs = json.loads(gh("api", "--paginate", "--slurp", WORKFLOW +
                          "/runs?event=workflow_dispatch&branch=main&created=%3E%3D" + date + "&per_page=100"))
        runs = [run for page in runs for run in page["workflow_runs"]]
    for run in runs:
        if run["status"] != "completed":
            continue
        if run["conclusion"] != "success":
            if job["run_id"]:
                update(job, status="falhou", note=run["conclusion"])
            continue
        artifacts = api(API + "/runs/" + str(run["id"]) + "/artifacts")["artifacts"]
        for a in artifacts:
            if a["name"] != "metalux-receipt" or a["expired"] or a["size_in_bytes"] > 65536:
                continue
            file = STATE / f"artifact-{a['id']}.zip"
            if file.is_file() and a.get("digest") and file.stat().st_size == a["size_in_bytes"]:
                raw = file.read_bytes()
            else:
                raw = gh("api", API + "/artifacts/" + str(a["id"]) + "/zip")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                info = z.getinfo("metalux-receipt.json")
                if info.file_size > 65536:
                    continue
                receipt = json.loads(z.read(info))
            if receipt.get("request") != request_for(job):
                continue
            digest = "sha256:" + hashlib.sha256(raw).hexdigest()
            if a.get("digest") and a["digest"] != digest:
                raise ValueError("Digest do ZIP divergente.")
            meta = receipt["workflow"]
            if (meta["run_id"], meta["commit"], meta["attempt"]) != (
                    str(run["id"]), run["head_sha"], str(run["run_attempt"])):
                raise ValueError("Metadados do recibo divergentes.")
            subprocess.run(["node", str(HERE / "verify.mjs")], input=json.dumps(receipt).encode(),
                           check=True, timeout=10, capture_output=True)
            with tempfile.TemporaryDirectory() as scratch:
                oracle = ATIVAR_MALHA_VIVA(job["text"], str(Path(scratch) / "memory.jsonl"), silent=True, incluir_guardioes=True)
            update(job, oracle=json.dumps(oracle, ensure_ascii=False), status="validado", run_id=run["id"], receipt=json.dumps(receipt),
                   note="Artefato " + str(a["id"]) + " · " + receipt["sha256"])
            return


def worker():
    while True:
        with db() as con:
            jobs = con.execute("SELECT * FROM jobs WHERE status IN ('fila','aguardando') ORDER BY created").fetchall()
        for job in jobs:
            try:
                if job["status"] == "fila":
                    dispatch(job)
                else:
                    reconcile(job)
            except Exception as exc:
                reason = str(exc)
                denied = job["status"] == "fila" and re.search(r'HTTP (401|403|404|422)', reason)
                update(job, status="falhou" if denied else "aguardando", note=reason[:450])
        WAKE.wait(30)
        WAKE.clear()


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, value, mime="application/json"):
        data = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self.reply(403, {})
        if self.path == "/":
            return self.reply(200, self.server.page, "text/html")
        match = re.fullmatch(r"/jobs/([a-f0-9-]{36})/resultado", self.path)
        if match:
            with db() as con:
                row = con.execute("SELECT * FROM jobs WHERE id=? AND status='validado'", (match[1],)).fetchone()
            if not row:
                return self.reply(404, {})
            return self.reply(200, dict(caso=row["id"], texto=row["text"], texto_sha256=row["digest"],
                                       oraculo_local=json.loads(row["oracle"]), recibo=json.loads(row["receipt"])))
        if self.path == "/jobs":
            with db() as con:
                rows = con.execute("SELECT id,digest,status,run_id,note FROM jobs ORDER BY created DESC LIMIT 30")
                return self.reply(200, [dict(row) for row in rows])
        return self.reply(404, {})

    def do_POST(self):
        if self.headers.get("Host") != HOST or self.headers.get("Origin") != ORIGIN:
            return self.reply(403, {})
        if self.path != "/jobs" or self.headers.get_content_type() != "application/json":
            return self.reply(400, {})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                return self.reply(413, {})
            ident = enqueue(json.loads(self.rfile.read(length)))
            self.reply(202, {"id": ident})
        except (KeyError, ValueError, TypeError) as exc:
            self.reply(400, {"error": str(exc)})


def main():
    STATE.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 3698), Handler)
    card_path = STATE / "card.html"
    card = card_path.read_bytes() if card_path.exists() else urlopen(CARD_URL, timeout=30).read()
    if hashlib.sha256(card).hexdigest() != CARD_SHA:
        raise ValueError("O HTML do Nó 22 diverge da versão conferida.")
    if not card_path.exists():
        card_path.write_bytes(card)
    panel = (HERE / "panel.html").read_bytes()
    server.page = card.replace(b"</main>", panel + b"</main>", 1)
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY, digest TEXT, text TEXT, parent TEXT, created TEXT, status TEXT,
            note TEXT, run_id INTEGER, receipt TEXT, oracle TEXT, UNIQUE(digest,parent))""")
    threading.Thread(target=worker, daemon=True).start()
    print("Card Box Metalux: " + ORIGIN, flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
