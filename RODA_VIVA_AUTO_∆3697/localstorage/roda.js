'use strict';

const prefixo = 'KOBLLUX_RODA_VIVA_DELTA3:';
const campos = [
  'kobllux', 'circuito', 'tema', 'VEEB', 'simbolos_fractais',
  'sumario', 'narrativa', 'arquivos', 'execution_time_sec',
];
const campo = id => document.getElementById(id);
const historico = campo('historico');
const mensagem = campo('mensagem');
let rodadaAtual;

function lerEstado(texto) {
  const estado = JSON.parse(texto.replace(/^\uFEFF/, ''));
  if (!estado || Array.isArray(estado) || typeof estado !== 'object' ||
      !campos.every(nome => Object.hasOwn(estado, nome)) ||
      estado.kobllux !== 'Fractal IO v3' ||
      !Number.isFinite(estado.execution_time_sec) ||
      estado.execution_time_sec < 0) {
    throw new Error('Estado Fractal IO v3 inválido ou incompleto.');
  }
  return estado;
}

async function importar(bytes) {
  const texto = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
  lerEstado(texto);
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  const sha = Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join('');
  const chave = prefixo + sha;
  const existente = localStorage.getItem(chave);
  if (existente === null) {
    localStorage.setItem(chave, texto);
  } else if (existente !== texto) {
    throw new Error('A rodada local tem conteúdo divergente para este SHA-256.');
  }
  carregarHistorico(sha);
  mensagem.textContent = existente === null ? 'Rodada selada no localStorage.' : 'Esta rodada já está salva.';
}

function carregarHistorico(selecionar) {
  const rodadas = Object.keys(localStorage)
    .filter(chave => chave.startsWith(prefixo) && /^[a-f0-9]{64}$/.test(chave.slice(prefixo.length)))
    .map(chave => {
      try {
        const estado = lerEstado(localStorage.getItem(chave));
        const data = typeof estado.timestamp === 'string' && Number.isFinite(Date.parse(estado.timestamp))
          ? new Date(estado.timestamp).toISOString() : '';
        return { sha: chave.slice(prefixo.length), data };
      } catch {
        return null;
      }
    })
    .filter(Boolean)
    .sort((a, b) => b.data.localeCompare(a.data) || a.sha.localeCompare(b.sha));

  if (!rodadas.length) {
    historico.replaceChildren(new Option('Sem rodadas salvas', ''));
    historico.disabled = true;
    return;
  }
  historico.replaceChildren(...rodadas.map(({ sha, data }) =>
    new Option(data ? `${new Date(data).toLocaleString('pt-BR')} · ${sha.slice(0, 12)}` : sha.slice(0, 12), sha)));
  historico.disabled = false;
  if (selecionar && rodadas.some(rodada => rodada.sha === selecionar)) historico.value = selecionar;
  mostrarRodada();
}

function elemento(tag, texto) {
  const node = document.createElement(tag);
  node.textContent = texto ?? '';
  return node;
}

function mostrarRodada() {
  const sha = historico.value;
  rodadaAtual = localStorage.getItem(prefixo + sha);
  const estado = lerEstado(rodadaAtual);
  campo('exportar').disabled = false;
  campo('conteudo').hidden = false;
  campo('selo').textContent = `SHA-256 do arquivo · ${sha}`;

  const trilha = Array.isArray(estado.trilha_criacao) ? estado.trilha_criacao : [];
  campo('trilha').replaceChildren(...trilha.filter(Boolean).map(ato => {
    const secao = document.createElement('section');
    secao.append(elemento('h3', ato.titulo), elemento('p', ato.texto));
    return secao;
  }));

  const arquetipos = Array.isArray(estado.arquetipos) ? estado.arquetipos : [];
  campo('arquetipos').replaceChildren(...arquetipos.filter(Boolean).map(arquetipo => {
    const item = document.createElement('li');
    item.append(elemento('strong', arquetipo.nome), elemento('span', arquetipo.funcao));
    return item;
  }));

  const fontes = Array.isArray(estado.fontes) ? estado.fontes : [];
  campo('fontes').replaceChildren(...fontes.filter(Boolean).map(fonte => {
    const item = elemento('li', fonte.titulo);
    const destino = typeof fonte.url === 'string' && URL.canParse(fonte.url) ? new URL(fonte.url) : null;
    if (destino?.protocol === 'https:') {
      const link = elemento('a', fonte.titulo);
      link.href = destino.href;
      link.rel = 'noreferrer';
      item.replaceChildren(link);
    }
    if (fonte.locator) item.append(document.createTextNode(` · ${fonte.locator}`));
    return item;
  }));
}

function informarErro(erro) {
  mensagem.textContent = erro instanceof Error ? erro.message : 'Falha ao acessar o estado local.';
}

campo('importar').addEventListener('change', async evento => {
  const arquivo = evento.target.files[0];
  if (!arquivo) return;
  try {
    await importar(await arquivo.arrayBuffer());
  } catch (erro) {
    informarErro(erro);
  } finally {
    evento.target.value = '';
  }
});

historico.addEventListener('change', mostrarRodada);
campo('exportar').addEventListener('click', () => {
  if (!rodadaAtual) return;
  const url = URL.createObjectURL(new Blob([rodadaAtual], { type: 'application/json' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'kobllux_last.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

async function iniciar() {
  carregarHistorico();
  mensagem.textContent = historico.disabled ? 'Importe um estado salvo no Google Drive.' : 'Memória local disponível.';
  if (new URLSearchParams(location.search).get('ativar') !== '1') return;
  const resposta = await fetch('./kobllux_last.json', { cache: 'no-store' });
  if (!resposta.ok) throw new Error('Estado da rodada indisponível. Você pode importar um JSON local.');
  await importar(await resposta.arrayBuffer());
}

iniciar().catch(informarErro);
