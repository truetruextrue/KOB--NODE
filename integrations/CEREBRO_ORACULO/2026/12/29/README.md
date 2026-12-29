# CÉREBRO-ORÁCULO · BLLUE_∆³ Dual Infodose

## Integração

- Lê snapshots públicos de memória/registro de JESUS_VERB-, KOBLLUX, KOBLLUX. e KOB--NODE.
- Indexa os registros em IndexedDB, sem sobrescrever o armazenamento existente do Dual App.
- Envolve MetaLuxMemoryBridge.resolve; trechos remotos entram no contexto somente quando os toggles de memória compartilhada e memória por URL já estiverem habilitados.
- Registra as conversas do Dual App em IndexedDB local e numa fila de saída local.
- Exporta a fila como JSONL para ingestão posterior por um fluxo autenticado.
- Oferece diagnóstico opcional de 127.0.0.1:3697/health e envio para /phi.

## Ligar ao HTML original

Adicione imediatamente antes de </body>:

<script src="./cerebro-oraculo-memory-bridge.v1.js"></script>

Não altere os blocos existentes. O script é um adaptador separado.

## API no navegador

- KOBLLUX_CEREBRO_ORACULO.connect()
- KOBLLUX_CEREBRO_ORACULO.search("termos")
- KOBLLUX_CEREBRO_ORACULO.status()
- KOBLLUX_CEREBRO_ORACULO.nodeHealth()
- KOBLLUX_CEREBRO_ORACULO.flushNode()
- KOBLLUX_CEREBRO_ORACULO.exportOutbox()

## Limites

1. A leitura pública não usa token GitHub.
2. INFODOSE, Kobllux-core e VERDADE-INTEGRAR- são privados e exigem backend autenticado ou workflow com permissão cross-repo.
3. O navegador não grava diretamente no GitHub; conversas ficam locais até exportação/ingestão autenticada.
4. NODE.FIELDS depende de runtime ligado e CORS/rede local; ainda não foi testado.
5. Google Drive não foi conectado nesta etapa.
6. A transferência binária exata do HTML para GitHub permanece pendente.

## Proveniência do HTML

Arquivo: Dual-App-Player12-Plus-CardPills-369-D7.html
Bytes: 586980
MD5: c79eb077e0b537f3225ce90efee0de71
SHA-256: b00e0a131053903dbbd78cca3f05e55a21e70646f63db1de9bbcbb666f6c970e

APPEND ONLY · 0x03 → 0x06 → 0x09 → 0x07
