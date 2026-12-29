#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KOBLLUX — ACTIVATE Δ7
Selagem com revalidação dos bytes do manifest.
Cria SELO.json, INDEX_PACKS.json e materializa assets em APP/_res e APP/_ui.
"""
from __future__ import annotations
import os, json, time, argparse, shutil, hashlib
from pathlib import Path

def read_json(p: Path):
    return json.loads(p.read_text(encoding='utf-8'))

def sha256(p: Path)->str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for ch in iter(lambda:f.read(1024*1024),b''): h.update(ch)
    return h.hexdigest()

def ensure_dirs(root: Path):
    p={'selar':root/'03_CASA'/'09_SELAR','app_res':root/'APP'/'_res','app_ui':root/'APP'/'_ui'}
    for d in p.values(): d.mkdir(parents=True,exist_ok=True)
    return p

def pick_dest(root: Path,item:dict,pack_dir:Path)->Path:
    src=pack_dir/item['path']; kind=item.get('kind')
    if kind in ('text','pdf'): return root/'APP'/'_ui'/src.name
    return root/'APP'/'_res'/src.name

def link_or_copy(src:Path,dst:Path,link:bool):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists(): return 'skip'
    if link:
        try:
            target=os.path.relpath(src, dst.parent)
            os.symlink(target,dst)
            return 'link'
        except OSError:
            pass
    shutil.copy2(src,dst)
    return 'copy'

def portable(root: Path, p: Path)->str:
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except Exception:
        return str(p)

def main():
    ap=argparse.ArgumentParser(description='KOBLLUX Activate Δ7')
    ap.add_argument('--root',required=True)
    ap.add_argument('--manifest',required=True)
    ap.add_argument('--pack-dir',required=True)
    ap.add_argument('--link',action='store_true')
    ap.add_argument('--allow-missing-hash',action='store_true')
    args=ap.parse_args()

    root=Path(os.path.expanduser(args.root)).resolve()
    manifest_path=Path(os.path.expanduser(args.manifest)).resolve()
    pack_dir=Path(os.path.expanduser(args.pack_dir)).resolve()
    manifest=read_json(manifest_path)
    P=ensure_dirs(root)

    verified=[]; errors=[]
    for it in manifest.get('items',[]):
        src=pack_dir/it['path']
        if not src.exists():
            errors.append({'path':it['path'],'error':'missing'}); continue
        actual=sha256(src); expected=it.get('sha256')
        if expected and actual != expected:
            errors.append({'path':it['path'],'error':'sha256_mismatch','expected':expected,'actual':actual}); continue
        if not expected and not args.allow_missing_hash:
            errors.append({'path':it['path'],'error':'sha256_missing'}); continue
        verified.append({**it,'sha256':actual})

    if errors:
        raise SystemExit(json.dumps({'status':'ABORTED','errors':errors},ensure_ascii=False,indent=2))

    epoch=int(time.time())
    selo={
        'schema':'KOBLLUX_SELO_V2',
        'pack':manifest.get('pack'),
        'sha256_pack':manifest.get('sha256_pack'),
        'manifest':portable(root,manifest_path),
        'ts':{'iso':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'epoch':epoch},
        'items':[{'path':it['path'],'sha256':it['sha256'],'kind':it.get('kind')} for it in verified],
        'law':'VERDADE × INTEGRAR ÷ Δ = ∞',
        'symbolic_signature':'3 × 6 × 9 × 7 = ∞',
        'frase':'UNO→DUAL→TRINITY→SELO ∴ menor custo → maior fluxo'
    }
    selo_path=P['selar']/f'SELO_{epoch}.json'
    selo_path.write_text(json.dumps(selo,ensure_ascii=False,indent=2),encoding='utf-8')

    index_path=P['selar'].parent/'INDEX_PACKS.json'
    idx=[]
    if index_path.exists():
        try: idx=read_json(index_path)
        except Exception: idx=[]
    entry={'manifest':portable(root,manifest_path),'selo':portable(root,selo_path),'sha256_pack':manifest.get('sha256_pack'),'ts':selo['ts']}
    if entry not in idx: idx.append(entry)
    index_path.write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding='utf-8')

    ops=[]
    for it in verified:
        src=pack_dir/it['path']; dst=pick_dest(root,it,pack_dir)
        ops.append({'path':it['path'],'to':portable(root,dst),'op':link_or_copy(src,dst,args.link),'sha256':it['sha256']})

    rep=P['selar']/f'ACTIVATE_REPORT_{epoch}.json'
    rep.write_text(json.dumps({'selo':portable(root,selo_path),'index':portable(root,index_path),'ops':ops},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'status':'SEALED','selo':portable(root,selo_path),'index':portable(root,index_path),'report':portable(root,rep),'mode':'link' if args.link else 'copy'},ensure_ascii=False))

if __name__=='__main__':
    main()
