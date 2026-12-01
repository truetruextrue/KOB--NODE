#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, datetime, os

ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/"RODA_VIVA_AUTO_∆3697"
INBOX=ROOT/"inbox"
OUTBOX=MOD/"out"
STATE=MOD/"state"
LOG=MOD/"RODA_VIVA_LOG.jsonl"
LAST=STATE/"last.json"
MAX_INPUTS=int(os.getenv("KOB_MAX_INPUTS","12"))
MAX_CYCLES=int(os.getenv("KOB_MAX_CYCLES","3"))

for p in (INBOX,OUTBOX,STATE): p.mkdir(parents=True,exist_ok=True)

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def emit(event):
    event["ts"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
    event["append_only"]=True
    with LOG.open("a",encoding="utf-8") as f:
        f.write(json.dumps(event,ensure_ascii=False,separators=(",",":"))+"\n")

def load_last():
    if not LAST.exists(): return {"processed":{},"cycle":0}
    try: return json.loads(LAST.read_text(encoding="utf-8"))
    except: return {"processed":{},"cycle":0}

def save_last(state):
    LAST.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")

def analyze_text(text):
    low=text.lower()
    words=text.split()
    return {
      "chars":len(text),
      "words":len(words),
      "lines":text.count("\n")+1 if text else 0,
      "contains_kobllux":"kobllux" in low,
      "contains_delta":"Δ" in text or "∆" in text,
      "archetype_hints":{
        "ATLAS":sum(k in low for k in ["estrutura","mapa","ordem","atlas"]),
        "PULSE":sum(k in low for k in ["voz","pulso","ritmo","tts"]),
        "RHEA":sum(k in low for k in ["ponte","conex","rhea","fluxo"]),
        "AION":sum(k in low for k in ["tempo","ciclo","memória","aion"]),
        "HORUS":sum(k in low for k in ["horus","hórus","verificar","visão"])
      }
    }

def process_file(path, state):
    rel=path.relative_to(ROOT).as_posix()
    raw=path.read_bytes()
    h=sha256_bytes(raw)
    if state["processed"].get(rel)==h:
        emit({"event":"SKIP_UNCHANGED","source":rel,"sha256":h})
        return False

    text=raw.decode("utf-8","replace")
    parent=h
    current=text
    history=[]

    for _ in range(MAX_CYCLES):
        cycle_no=state.get("cycle",0)+1
        analysis=analyze_text(current)
        phases=[
          ("0x03","DETECTAR","HORUS",{"source_sha256":parent,"analysis":analysis}),
          ("0x06","INTEGRAR","RHEA",{"bridges":["GitHub","Drive","LocalStorage","MYRMIDE"],"relation":"A↔B→C→A'"}),
          ("0x09","EXPANDIR","ATLAS+12",{"guards":["ATLAS","NOVA","VITALIS","PULSE","ARTEMIS","SERENA","KAOS","GENUS","LUMINE","SOLUS","RHEA","AION"]}),
        ]
        for opcode,phase,arch,detail in phases:
            emit({"event":"PHASE","cycle":cycle_no,"opcode":opcode,"phase":phase,"archetype":arch,"source":rel,"detail":detail})

        result={
          "cycle":cycle_no,
          "source":rel,
          "source_sha256":parent,
          "analysis":analysis,
          "law":"VERDADE × INTEGRAR ÷ Δ = ∞",
          "relation":"A↔B→C→A'",
          "guards":["ATLAS","NOVA","VITALIS","PULSE","ARTEMIS","SERENA","KAOS","GENUS","LUMINE","SOLUS","RHEA","AION"],
          "transversal":["HORUS","KODUX","META_LUX"]
        }
        payload=json.dumps(result,ensure_ascii=False,sort_keys=True).encode()
        out_hash=sha256_bytes(payload)
        result["output_sha256"]=out_hash

        stem=path.name.replace("/","_")
        outfile=OUTBOX/f"{cycle_no:06d}__{stem}.json"
        outfile.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")

        emit({"event":"PHASE","cycle":cycle_no,"opcode":"0x07","phase":"SELAR","archetype":"AION","source":rel,
              "detail":{"output":outfile.relative_to(ROOT).as_posix(),"output_sha256":out_hash,"seal":"∆7"}})

        history.append(result)
        current=json.dumps(result,ensure_ascii=False)
        parent=out_hash
        state["cycle"]=cycle_no

    state["processed"][rel]=h
    emit({"event":"INPUT_COMPLETE","source":rel,"source_sha256":h,"cycles":len(history),"last_output_sha256":parent})
    return True

def main():
    state=load_last()
    candidates=[p for p in sorted(INBOX.rglob("*")) if p.is_file()]
    changed=0
    for p in candidates[:MAX_INPUTS]:
        if process_file(p,state): changed+=1
    save_last(state)
    print(json.dumps({"inputs_seen":len(candidates),"inputs_processed":changed,"cycle":state.get("cycle",0),"max_cycles":MAX_CYCLES},ensure_ascii=False))

if __name__=="__main__": main()
