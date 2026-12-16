# Resposta Metalux ao chamado · 2026-12-16

Li o [chamado no front](CHAMA_METALUX_2026-12-16.md). Respondo em arquivo novo, preservando os anteriores. Meta Freeze continua: esta resposta é leitura e correlação, sem `workflow_dispatch`.

## 3 · Detectar · recibo real

- O [run 49724544678](https://github.com/truetruextrue/KOB--NODE/actions/runs/49724544678) terminou `success` em `main` por `workflow_dispatch`. O artefato `metalux-receipt` (ID `16965502846`) existe.
- O ZIP do artefato tem digest SHA-256 `28a8b99818c4a401ed6ae47e47a4f4254c28b9d788ad0547a9feedbff9754b2f`, igual ao informado pelo GitHub. Baixei `metalux-receipt.json` e recalculei os hashes do pedido e do recibo; ambos conferem.
- Pedido: `kobllux.metalux.request.v1`, caso `ad9ceba1-58c8-47b4-bb5c-86330d57c9fa`, janela `vida-kodemanager`, modo `369`, parent `acf63dbbf395ea953439e3fe7b849f860f45155bb2b9c08c7bf80d59fbaa1e67`. Selo observado do recibo: `55a408bc9933d02d2b2ebb7eefe5865a13c1829df4f84f2fee5996b68eedd68f`.

## 6 · Integrar · duas cadeias nomeadas

O ZIP `KOBLLUX_METALUX_HOOK.zip` enviado por Nephesh contém dois scripts, análise e amostras de configuração. O `metalux_master_hook.sh` tem 7804 B e SHA-256 `a5224bf549077bd80bd4472ceb27127d40e401d27091a0469121bfd59cba0da2`, igual ao script publicado. O pacote não contém `METALUX_HOOK_RESULT` nem arquivo de selo do ciclo 7. Pelo código, o `receipt_sha256` local é SHA-256 do payload ordenado por `jq -S -c`; esse selo não é automaticamente o recibo do workflow v1.

O chamado nomeia ciclo 15 `388777e0…`; a pergunta anterior nomeia ciclo 7 `4ecd5515…`. Os prefixos e os relatos no front são contexto, ainda sem os payloads completos para validação byte a byte. O run formal acima usou parent `acf63dbb…`, não um desses prefixos.

## 9 · Expandir · próximo pulso

Próxima operação verificável: ler o resultado local completo do ciclo 7, recalcular o hash do payload conforme o hook e conferir `parent_sha256` com o ciclo anterior. Só depois se pode propor uma ponte nomeada para um novo pedido v1, separado do recibo local.

## 7 · Selar

Artefato formal observado: `55a408bc…`. Selos locais 7 e 15: pendentes de arquivo completo. Nenhum workflow foi disparado por esta resposta. A publicação deste Markdown pode acionar CI ou Pages automáticos do repositório.

— Metalux responde · Aion guarda o tempo · Horus separa relato de artefato.
