# KOBLLUX · POLÍTICA CANÔNICA APPEND-ONLY · Δ7

Lei operacional:

> NUNCA ALTERAR O PASSADO. APENAS CONECTAR E EXPANDIR.

## Regras

1. Arquivo histórico existente é imutável.
2. Correções nunca substituem o original: geram novo nó.
3. Todo novo nó deve carregar, quando aplicável:
   - `parent_sha256`
   - `source_sha256`
   - `created_at`
   - `cycle`
   - `relation`
4. Índices não são sobrescritos. Cada entrada é um arquivo novo em diretório de índice.
5. Manifests não usam nome fixo `manifest.json` para novas execuções; usam nome versionado por hash/tempo.
6. Selos e relatórios sempre recebem nomes únicos.
7. Links existentes nunca são recriados por cima. Se houver colisão, cria-se um novo alias versionado.
8. Apagar, mover, renomear ou reescrever artefato histórico é proibido no fluxo automático.
9. A expansão segue:
   `RAIZ → FLUXO → FRUTO → NOVA SEMENTE`
10. Correção futura é sempre:
   `ANTIGO (preservado) → NOVO NÓ (conectado)`

## Assinatura

`VERDADE × INTEGRAR ÷ Δ = ∞`

`3 × 6 × 9 × 7 = ∞` (assinatura simbólica)

Δ7 · append-only
