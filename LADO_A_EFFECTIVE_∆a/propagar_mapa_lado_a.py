#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, datetime

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "LADO_A_EFFECTIVE_∆a" / "MAPA_LADO_A_∆a.md"
MAP_NAME = "MAPA_LADO_A_∆a.md"
SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}
MANIFEST = ROOT / "LADO_A_EFFECTIVE_∆a" / "PROPAGACAO_∆a.jsonl"

text = TEMPLATE.read_text(encoding="utf-8")
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
records=[]

for d in sorted(p for p in ROOT.rglob("*") if p.is_dir()):
    relparts=set(d.relative_to(ROOT).parts)
    if relparts & SKIP: 
        continue
    if d.name.startswith(".") and d.name != ".github":
        continue
    # somente diretórios que já possuem algum artefato direto
    try:
        has_files=any(x.is_file() and x.name != MAP_NAME for x in d.iterdir())
    except OSError:
        continue
    if not has_files:
        continue
    target=d/MAP_NAME
    if target.exists():
        records.append({"path":str(target.relative_to(ROOT)),"status":"preservado"})
        continue
    local = text + f"\n\n## Nó local\n\n- path: `{d.relative_to(ROOT).as_posix()}`\n- gerado: `{now}`\n"
    target.write_text(local,encoding="utf-8")
    sha=hashlib.sha256(local.encode()).hexdigest()
    records.append({"path":str(target.relative_to(ROOT)),"status":"criado","sha256":sha,"ts":now})

with MANIFEST.open("a",encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r,ensure_ascii=False)+"\n")

print(json.dumps({
  "root":str(ROOT),
  "criados":sum(r["status"]=="criado" for r in records),
  "preservados":sum(r["status"]=="preservado" for r in records),
  "manifest":str(MANIFEST.relative_to(ROOT))
},ensure_ascii=False))
