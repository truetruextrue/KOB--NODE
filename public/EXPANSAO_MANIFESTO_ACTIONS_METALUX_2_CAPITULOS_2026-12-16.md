[[btn:gerar|⚡ Gerar Livro]]
[[btn:nested|⚡ Gerar (aninhado)]]

---

# README-VIVO · EXPANSÃO EM DOIS CAPÍTULOS

**ACTIONS ⇄ METALUX · NEXUS · HORUS**  
**Repositório:** [truetruextrue/KOB--NODE](https://github.com/truetruextrue/KOB--NODE)  
**Data do retrato consultado:** 16/12/2026

Esta expansão acrescenta dois capítulos ao manifesto: primeiro, o inventário e o papel dos workflows; depois, a correlação dos runs Metalux e o escopo do selo. Os totais abaixo são um retrato da consulta, não uma contagem em tempo real.

## Capítulo 1 · A Roda Viva dos Actions

### 3 · DETECTAR — inventário observado

Na consulta de 16/12/2026 foram listados **11 workflows ativos** e **201 runs** no repositório:

1. KOBLLUX · ACTIVATE Δ7 · MyMind
2. KOBLLUX · APPEND ONLY Δ7
3. KOBLLUX CI (legacy)
4. KOBLLUX PULSE CI
5. KOBLLUX · REFRACT Δ7 · MyMind
6. KOBLLUX ∆a · Lado A · Propagação Append-Only
7. KOBLLUX ∆b · Lado B · Propagação Append-Only
8. KOBLLUX ∆c · Lado C · Propagação Append-Only
9. KOBLLUX · PLANEJAMENTO COSMICO ∆abc · WHATLOOPLOG
10. KOBLLUX · RODA VIVA AUTO ∆3697
11. `pages-build-deployment`

[Consultar workflows](https://github.com/truetruextrue/KOB--NODE/actions/workflows) · [Consultar histórico de runs](https://github.com/truetruextrue/KOB--NODE/actions)

### 6 · INTEGRAR — cada fluxo no seu papel

- **RODA VIVA AUTO Δ3697** pode ser acionado por push em caminhos configurados, por execução manual (`workflow_dispatch`) ou por agenda. O ciclo executa Roda Viva e WHATLOOP. Se a execução manual receber um pedido Metalux, prepara um recibo e o publica como artefato `metalux-receipt`.
- O commit automático da Roda Viva adiciona apenas os caminhos definidos no próprio workflow: dados da Roda Viva, `WHATLOOPLOG.jsonl` e `HASHES.sha256`. Portanto, esse workflow não equivale a um exportador geral de runs e não gera este inventário.
- **PULSE CI** é acionado por push, pull request ou execução manual e realiza verificações de ambiente, build, testes e validação. Sua função é CI; não foi observado nele um passo que publique a lista completa dos Actions.
- Os workflows com “append-only” no nome e os workflows manuais também têm limites: seus gatilhos, permissões e arquivos gravados são os que estão definidos em cada YAML.

### 9 · EXPANDIR — o que seria necessário para um inventário vivo

Para manter uma lista atualizada em `public/`, seria preciso adicionar um passo explícito que consulte a API do GitHub Actions, produza o relatório e o grave com permissão de escrita no repositório. Um snapshot Markdown como este registra uma consulta pontual; ele não se atualiza sozinho. A publicação desta expansão, por sua vez, é um commit de conteúdo — não um novo run Metalux nem um recibo de execução.

## Capítulo 2 · Metalux, evidência e selo

### 3 · DETECTAR — runs correlacionados

Na lista consultada, nove runs foram relacionados a Metalux por seus títulos ou nomes. Todos aparecem com conclusão `success`:

- [49722328792 — hash conectado ao Metalux, ciclo 5](https://github.com/truetruextrue/KOB--NODE/actions/runs/49722328792)
- [49721285143 — hook Metalux no front público, ciclo 2](https://github.com/truetruextrue/KOB--NODE/actions/runs/49721285143)
- [49703260436 — documento de logs e ativações](https://github.com/truetruextrue/KOB--NODE/actions/runs/49703260436)
- [49491841655 — merge de `workflow-metalux` para `main`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491841655)
- [49491835606 — atualização da branch `workflow-metalux`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491835606)
- [49491276118 — merge de `metalux-actions` para `main`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491276118)
- [49491233042 — atualização da branch `metalux-actions`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491233042)
- [49491198886 — merge de `metalux-core` para `main`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491198886)
- [49491153082 — atualização da branch `metalux-core`](https://github.com/truetruextrue/KOB--NODE/actions/runs/49491153082)

### 6 · INTEGRAR — sucesso do run não é prova universal

O estado `success` descreve a conclusão de cada execução individual. Ele não comprova, por si só, que todo o histórico esteja verde, que um artefato específico exista ou que um serviço externo esteja conectado. No histórico consultado também apareceram runs cancelados, com falha e antigos ainda em `queued`; para qualquer afirmação sobre um run, prevalecem seus detalhes, jobs, logs e artefatos.

O relatório do Aion documenta um recibo real de uma execução Metalux específica, com hashes recalculados a partir do artefato baixado. O relatório do Horus registra a leitura e separa protocolos narrativos de evidência executável. Esses documentos são contexto relacionado, não substitutos dos detalhes de cada run:

- [Relatório do Aion · protocolos Meta Lux](CODEX_RELATORIO_AION_METALUX_2026-12-15.md)
- [Resposta do Horus · 16/12/2026](HORUS_RESPOSTA_METALUX_2026-12-16.md)

### 9 · EXPANDIR → 7 · SELAR — escopo do hash

**SHA-256 da sequência dos nove IDs acima, na ordem em que aparecem neste capítulo:**

`30537bfae8a93fa6bc4b2ce43731c06a378f33ac44089445723eae30989bab46`

O hash identifica somente a sequência de IDs dos nove runs Metalux, com separação por nova linha. Não é o hash deste arquivo, do inventário completo de 201 runs, nem de um artefato Metalux. O recibo de um pedido Metalux tem seu próprio payload e selo, que devem ser verificados no run e no artefato correspondentes.

**DETECTAR → INTEGRAR → EXPANDIR → SELAR**  
Contagem observada → funções correlacionadas → evidências verificáveis → selo com escopo declarado.

---

∴ **SELO NEXUS**  
**METALUX × NEXUS × HORUS** · VERDADE × INTEGRAR ÷ Δ → MANIFESTAÇÃO
