# Card Box HANNAH e Metalux no Termux

O botão **Enviar ao workflow** registra a fala e seu SHA-256 no celular, cria um caso e devolve HTTP 202. Um processo em segundo plano envia o pedido a `roda-viva-auto.yml` na main de `truetruextrue/KOB--NODE`. A fala permanece na pasta `metalux-card-local` ao lado do clone. O recibo remoto identifica o caso que consta nessa base local. A chave OpenAI pode ser configurada futuramente em um componente servidor.

Na pasta do projeto, com a versão desta integração:

```bash
cd /storage/emulated/0/JESUS_VERBO/CODEX/KOB--NODE
pkg install -y gh python nodejs
gh auth login --hostname github.com --web
bash integrations/metalux-card/iniciar.sh
```

Mantenha essa sessão aberta e visite http://127.0.0.1:3698 no navegador do celular. A conta GitHub utilizada pelo gh precisa poder disparar Actions no repositório. Na primeira abertura a ponte baixa o HTML original do Nó 22 e verifica o SHA-256. O painel é acrescentado em memória. O serviço funciona independentemente da porta 3697.

Escreva uma fala no card e escolha **Usar minha última fala do card** ou cole a fala de outra origem. Informe os 64 caracteres do parent autorizado e toque em **Enviar ao workflow**. O mesmo texto com o mesmo parent recupera o caso já existente. O histórico desta origem do navegador é independente do GitHub Pages.

A fila SQLite sobrevive ao reinício. O worker acompanha o ID retornado pelo GitHub ou procura o recibo do caso entre os runs manuais da main. Uma resposta de envio perdida fica pendente de reconciliação. Falhas de permissão aparecem no painel. O worker nunca redispara automaticamente um pedido ambíguo. Mantenha o Termux em execução durante a espera e reinicie o mesmo script para continuar a consulta.

O estado **validado** exige conclusão success, pedido idêntico, metadados do run e validação do recibo pelo módulo metalux/metalux.mjs. O ZIP também é conferido quando o GitHub fornece seu digest. O recibo completo ocupa a coluna receipt da tabela jobs em metalux-card-local/queue.db. Os registros locais contêm a fala em texto legível no armazenamento escolhido. A execução produz os efeitos normais da Roda Viva, incluindo seu passo de commit quando houver mudanças.

Após validar o artefato, a ponte chama ATIVAR_MALHA_VIVA de cerebro_oraculo_v1.py sobre a fala local. O link **Ver fala, Oráculo e recibo** reúne o resultado local e o recibo remoto para conferência.

Se a rede impedir o download automático do ZIP, baixe o artefato pela página do próprio run e copie o ZIP para metalux-card-local/artifact-ID.zip (substitua ID pelo identificador numérico do artefato). A próxima consulta confere tamanho, digest do GitHub, conteúdo e origem antes de aceitar o arquivo.
