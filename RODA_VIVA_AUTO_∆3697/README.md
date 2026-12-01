# RODA VIVA AUTO ∆3697

Motor automático append-only.

## Fluxo

input novo em `inbox/`
→ 0x03 DETECTAR
→ 0x06 INTEGRAR
→ 0x09 EXPANDIR
→ 0x07 SELAR
→ `out/*.json`
→ checkpoint `state/last.json`
→ WHATLOOPLOG
→ próximo ciclo.

A retroalimentação ocorre dentro da execução: o output do ciclo N vira o estado de entrada do ciclo N+1.

Ela **não copia o próprio output de volta para inbox**, evitando crescimento infinito e tempestade de commits.

## Disparos

- push em `inbox/**`
- alteração de `config.json`
- execução manual
- relógio de 15 minutos

## Limites

- máximo 12 inputs por run
- máximo 3 ciclos internos por input
- SHA-256 impede reprocessamento de input inalterado
- fontes nunca são apagadas ou sobrescritas

## Guardas

HÓRUS verifica.
RHEA integra pontes.
12 arquétipos registram checks funcionais.
AION sela tempo/ledger.
