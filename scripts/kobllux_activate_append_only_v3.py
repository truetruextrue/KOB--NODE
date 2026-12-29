#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KOBLLUX ACTIVATE APPEND-ONLY v3
Nunca reescreve artefatos antigos. Só cria novos nós, conexões e selos.
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, time
from pathlib import Path

def sha256(p: Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda:f.read(1024*1024), b""):
            h.update(ch)
    return h.hexdigest()

def write_new(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"APPEND_ONLY: recusado sobrescrever {path}")
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")

def portable(root: Path, p: Path)->str:
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except Exception:
        return str(p)

def kind_of(p: Path)->str:
    e=p.suffix.lower()
    if e in {".png",".jpg",".jpeg",".webp"}: return "image"
    if e in {".wav",".mp3",".m4a",".aac",".flac",".ogg"}: return "audio"
    if e in {".glb",".gltf",".obj",".fbx",".stl"}: return "model3d"
    if e in {".md",".txt",".json",".yaml",".yml",".csv"}: return "text"
    if e==".pdf": return "pdf"
    if e==".zip": return "archive"
    return "other"

def scan_pack(pack: Path):
    items=[]
    for p in sorted(x for x in pack.rglob("*") if x.is_file()):
        # ignora manifests gerados para não autoalimentar o próprio pack
        if "/manifests/" in ("/"+p.as_posix()+"/"):
            continue
        rel=p.relative_to(pack).as_posix()
        items.append({"path":rel,"sha256":sha256(p),"kind":kind_of(p),"size":p.stat().st_size})
    return items

def manifest_hash(items):
    canon="\n".join(f'{x["path"]}\t{x["sha256"]}\t{x["kind"]}\t{x["size"]}' for x in items)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()

def materialize(root:Path, pack:Path, item:dict, pack_hash:str, link:bool):
    src=pack/item["path"]
    base = root/"APP"/("_ui" if item["kind"] in ("text","pdf") else "_res")
    base.mkdir(parents=True,exist_ok=True)
    dst=base/src.name
    if dst.exists() or dst.is_symlink():
        # Nunca toca no alias antigo; cria alias novo associado ao pack.
        dst=base/f"{src.stem}__{pack_hash[:12]}{src.suffix}"
    if dst.exists() or dst.is_symlink():
        return {"path":item["path"],"op":"preserved_existing","to":portable(root,dst)}
    if link:
        try:
            os.symlink(os.path.relpath(src,dst.parent),dst)
            op="link"
        except OSError:
            shutil.copy2(src,dst)
            op="copy"
    else:
        shutil.copy2(src,dst)
        op="copy"
    return {"path":item["path"],"op":op,"to":portable(root,dst),"sha256":item["sha256"]}

def latest_seal(root:Path):
    seals=sorted((root/"03_CASA"/"09_SELAR").glob("SELO_*.json")) if (root/"03_CASA"/"09_SELAR").exists() else []
    if not seals: return None, None
    p=seals[-1]
    return portable(root,p), sha256(p)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--pack-dir",required=True)
    ap.add_argument("--link",action="store_true")
    ap.add_argument("--cycle",default="append-only")
    args=ap.parse_args()

    root=Path(args.root).resolve()
    pack=Path(args.pack_dir).resolve()
    items=scan_pack(pack)
    pack_sha=manifest_hash(items)
    epoch=int(time.time())
    stamp=time.strftime("%Y%m%dT%H%M%SZ",time.gmtime(epoch))
    parent_path,parent_sha=latest_seal(root)

    manifest={
      "schema":"KOBLLUX_MANIFEST_APPEND_ONLY_V3",
      "pack":portable(root,pack),
      "sha256_pack":pack_sha,
      "created_at":stamp,
      "items":items,
      "law":"VERDADE × INTEGRAR ÷ Δ = ∞",
      "append_only":True
    }
    manifest_path=pack/"manifests"/f"MANIFEST_{stamp}_{pack_sha[:16]}.json"
    write_new(manifest_path,manifest)

    ops=[materialize(root,pack,it,pack_sha,args.link) for it in items]

    selo={
      "schema":"KOBLLUX_SELO_APPEND_ONLY_V3",
      "append_only":True,
      "created_at":stamp,
      "cycle":args.cycle,
      "pack":portable(root,pack),
      "sha256_pack":pack_sha,
      "manifest":portable(root,manifest_path),
      "parent_seal":parent_path,
      "parent_sha256":parent_sha,
      "relation":"parent → connect → expand → new_node",
      "items":[{"path":x["path"],"sha256":x["sha256"],"kind":x["kind"]} for x in items],
      "ops":ops
    }
    selo_path=root/"03_CASA"/"09_SELAR"/f"SELO_APPEND_{stamp}_{pack_sha[:16]}.json"
    write_new(selo_path,selo)

    index_entry={
      "schema":"KOBLLUX_INDEX_ENTRY_V1",
      "append_only":True,
      "created_at":stamp,
      "sha256_pack":pack_sha,
      "manifest":portable(root,manifest_path),
      "selo":portable(root,selo_path),
      "parent_seal":parent_path,
      "parent_sha256":parent_sha
    }
    index_path=root/"03_CASA"/"INDEX_PACKS.d"/f"ENTRY_{stamp}_{pack_sha[:16]}.json"
    write_new(index_path,index_entry)

    report={
      "status":"SEALED_APPEND_ONLY",
      "pack_sha256":pack_sha,
      "items":len(items),
      "manifest":portable(root,manifest_path),
      "selo":portable(root,selo_path),
      "index_entry":portable(root,index_path),
      "parent_sha256":parent_sha
    }
    report_path=root/"03_CASA"/"09_SELAR"/f"ACTIVATE_APPEND_REPORT_{stamp}_{pack_sha[:16]}.json"
    write_new(report_path,report)
    print(json.dumps(report,ensure_ascii=False))

if __name__=="__main__":
    main()
