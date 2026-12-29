#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KOBLLUX — REFRACT Δ7
Auditoria fractal segura: dry-run real por padrão.
- Scaneia root e pack
- SHA-256 completo
- Duplicados, grandes, nomes problemáticos e imagens fora de 9:19.5
- Gera relatório e propostas
- Só cria/move/linka com --apply
"""
from __future__ import annotations
import os, io, json, time, argparse, hashlib, re, shutil
from pathlib import Path, PurePosixPath
from collections import defaultdict

IMG_EXT={'.png','.jpg','.jpeg','.webp'}
AUDIO_EXT={'.wav','.mp3','.m4a','.aac','.flac','.ogg'}
MODEL_EXT={'.glb','.gltf','.obj','.fbx','.stl'}
TEXT_EXT={'.md','.txt','.json','.yaml','.yml','.csv'}
ALL_EXT=IMG_EXT|AUDIO_EXT|MODEL_EXT|TEXT_EXT|{'.pdf','.zip'}

def sha256(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for ch in iter(lambda: f.read(1024*1024), b''):
            h.update(ch)
    return h.hexdigest()

def kind_of(p: Path)->str:
    e=p.suffix.lower()
    if e in IMG_EXT: return 'image'
    if e in AUDIO_EXT: return 'audio'
    if e in MODEL_EXT:return 'model3d'
    if e in TEXT_EXT: return 'text'
    if e=='.pdf': return 'pdf'
    if e=='.zip': return 'archive'
    return 'other'

def img_size(p: Path):
    try:
        from PIL import Image
        with Image.open(p) as im:
            return im.size
    except Exception:
        return None

def bad_name(name: str)->bool:
    return bool(re.search(r'[\\:*?"<>|\x00-\x1f]', name)) or name != name.strip() or '  ' in name

def build_tree(paths:list[str])->str:
    out=io.StringIO()
    for p in sorted(paths):
        parts=list(PurePosixPath(p).parts)
        for j,part in enumerate(parts):
            if j == len(parts)-1:
                out.write(('   '*j)+'└─ '+part+'\n')
    return out.getvalue()

def scan_dir(base: Path):
    items=[]
    if not base.exists():
        return items, ''
    for root,_,files in os.walk(base):
        for n in files:
            p=Path(root)/n
            rel=p.relative_to(base).as_posix()
            k=kind_of(p)
            s=p.stat().st_size
            it={'path':rel,'kind':k,'size':s,'sha256':sha256(p),'name_problem':bad_name(n)}
            if k=='image':
                sz=img_size(p)
                if sz:
                    it['w'],it['h']=sz
                    ar=(it['w']/it['h']) if it['h'] else 0
                    it['aspect_ratio']=round(ar,6)
                    it['ar_ok']=abs(ar-(9/19.5)) < 0.01
            items.append(it)
    return items, build_tree([it['path'] for it in items])

def destination_for(root: Path, item: dict, src: Path)->Path:
    if item['kind']=='image': return root/'APP'/'_res'/src.name
    if item['kind']=='model3d': return root/'ASSETS'/'models'/src.name
    if item['kind']=='text': return root/'DOCS'/src.name
    return root/'ARCHIVE'/src.name

def main():
    ap=argparse.ArgumentParser(description='KOBLLUX Refract Δ7')
    ap.add_argument('--root', required=True)
    ap.add_argument('--pack', required=True)
    ap.add_argument('--out', default='refract_report.json')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--link', action='store_true')
    ap.add_argument('--large-mb', type=int, default=100)
    args=ap.parse_args()

    root=Path(os.path.expanduser(args.root)).resolve()
    pack=Path(os.path.expanduser(args.pack)).resolve()
    root_items,root_tree=scan_dir(root)
    pack_items,pack_tree=scan_dir(pack)

    dup=defaultdict(list)
    for src_name, seq in [('root',root_items),('pack',pack_items)]:
        for it in seq:
            dup[it['sha256']].append({'src':src_name,'path':it['path']})

    props=[]
    for it in pack_items:
        src=pack/it['path']
        dst=destination_for(root,it,src)
        props.append({
            'path':it['path'],'sha256':it['sha256'],'kind':it['kind'],'size':it['size'],
            'suggested':str(dst),'name_problem':it.get('name_problem',False),
            'ar_ok':it.get('ar_ok'),'large':it['size'] >= args.large_mb*1024*1024
        })

    report={
        'schema':'KOBLLUX_REFRACT_V2',
        'law':'VERDADE × INTEGRAR ÷ Δ = ∞',
        'symbolic_signature':'3 × 6 × 9 × 7 = ∞',
        'ts':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'root':str(root),'pack':str(pack),
        'root_tree':root_tree,'pack_tree':pack_tree,
        'duplicates':{h:v for h,v in dup.items() if len(v)>1},
        'root_count':len(root_items),'pack_count':len(pack_items),
        'proposals':props,
        'applied':bool(args.apply)
    }
    Path(args.out).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

    if args.apply:
        for pr in props:
            src=pack/pr['path']; dst=Path(pr['suggested']); dst.parent.mkdir(parents=True,exist_ok=True)
            if dst.exists(): continue
            if args.link:
                try: os.symlink(src,dst)
                except OSError: shutil.copy2(src,dst)
            else:
                shutil.copy2(src,dst)

    print(json.dumps({'report':args.out,'root_count':len(root_items),'pack_count':len(pack_items),'applied':bool(args.apply)},ensure_ascii=False))

if __name__=='__main__':
    main()
