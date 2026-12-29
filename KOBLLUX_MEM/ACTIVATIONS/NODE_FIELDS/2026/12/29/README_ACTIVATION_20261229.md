# KOBΦ-NODE.FIELDS — integração e ativação

**Registro:** 2026-12-29  
**Repositório:** `truetruextrue/KOB--NODE`  
**Branch:** `kobllux-refract-mymind`  
**Política:** APPEND ONLY

## Estado confirmado

- Os arquivos-fonte `package.json`, `scripts/termux-node-fields-0x00.sh` e `src/node-fields-server.js` foram lidos na branch indicada.
- O servidor declara o host padrão `127.0.0.1`, porta `3697` e rotas `/health`, `/fields`, `/context`, `/commands`, `/logs`, `/cadial`, `/core`, `/patch-phi`, `/pulse`, `/phi` e `/ui`.
- A ativação no Android ainda exige confirmação real via Termux.

## Correção de raiz

O bootstrap usa `$HOME/KOB--NODE` quando `KOBLLUX_ROOT` não está definida. Para evitar uma segunda instalação, defina a raiz já estabelecida antes do bootstrap:

```bash
ROOT="/storage/emulated/0/JESUS_VERBO/KOBΦ-NODE"; cd "$ROOT" && export KOBLLUX_ROOT="$ROOT" && bash scripts/termux-node-fields-0x00.sh
```

Depois:

```bash
cd "/storage/emulated/0/JESUS_VERBO/KOBΦ-NODE" && ./activate-node-fields.sh
```

Em outra sessão do Termux:

```bash
curl -fsS http://127.0.0.1:3697/health
curl -fsS http://127.0.0.1:3697/fields
```

A resposta esperada de saúde é `{"status":"CRISTALIZADO","node":"KOBΦ-NODE.FIELDS"}`. Só declarar o nó local ativo depois de receber essa saída real.

## Governança

- Não modificar os arquivos-fonte existentes neste registro.
- Não versionar `state/node_fields/` nem `dist/` como estado de runtime.
- Preservar logs, pulsos e saídas locais; sincronização deve ser uma etapa explícita.
- Pipeline: `0x03 DETECTAR → correlacionar → 0x06 INTEGRAR → correlacionar → 0x09 EXPANDIR → correlacionar → 0x07 SELAR`.

## Google Drive

A réplica no Drive permanece pendente: o conector Google Drive aparece como `DISABLED_BY_ADMIN / NOT_AVAILABLE` nesta sessão. Nenhum arquivo foi criado ou alterado no Drive.
