// Hedgehog.risk: os tipos de exercício. Cada um monta a sua área e sabe conferir a própria resposta.
//   escolha     uma opção certa entre três ou quatro (rádio nativo, com o porquê de cada opção)
//   multipla    marcar todas as opções que valem (caixas de marcar)
//   classificar pôr cada item num grupo (um grupo de rádios por item)
//   ordenar     pôr em ordem com Subir e Descer (etapas de um processo)
//   lab         a bancada de contas (js/jogo/bancada.js), com metas
//   numero      calcular um valor
//   conversa    mensagens que chegam aos poucos; parar e conferir está sempre à mão e nunca é punido
//   trecho      ler uma apólice: dizer se o caso está coberto e apontar a cláusula que decide
// Contextos (antes das opções): recibos, tabela, nota, ficha e fluxo.
import { t, tx, L } from './i18n.js';
import { h, s, rico, numeroBR } from './ui.js';

// nome do grupo em caixa baixa e sem parêntese: “Projeto (temporário, resultado único)” vira “Projeto: temporário, resultado único”
const nomeGrupo = c => tx(c.nome).replace(/^(.+?)\s*\((.+)\)\s*$/, '$1: $2');
const curtoGrupo = c => tx(c.nome).replace(/\s*[(:].*$/, '');
import { bancada } from './bancada.js';

let serie = 0;
const novoId = p => `${p}-${++serie}`;

// ---------- contextos ----------
export function contexto(c) {
  if (c.tipo === 'recibos') return h('div', { class: 'recibos' }, c.itens.map(r => h('div', { class: 'recibo' }, h('b', {}, tx(r.rot)), h('span', {}, tx(r.val)))));
  if (c.tipo === 'tabela') return tabela(c.colunas, c.linhas, c.legenda);
  if (c.tipo === 'nota') return h('div', { class: 'nota-papel' }, c.titulo ? h('p', { class: 'nota-tit' }, tx(c.titulo)) : null, rico(c.texto));
  if (c.tipo === 'ficha') return h('dl', { class: 'ficha-cat' }, c.titulo ? h('p', { class: 'nota-tit' }, tx(c.titulo)) : null,
    c.linhas.map(([k, v]) => h('div', {}, h('dt', {}, tx(k)), h('dd', {}, tx(v)))));
  if (c.tipo === 'fluxo') return fluxo(c);
  return null;
}

function tabela(colunas, linhas, legenda, marcar) {
  return h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(legenda) || L('Tabela', 'Table') },
    h('table', { class: 'tab-papel' },
      legenda ? h('caption', {}, tx(legenda)) : null,
      h('thead', {}, h('tr', {}, colunas.map(c => h('th', { scope: 'col' }, tx(c))))),
      h('tbody', {}, linhas.map((l, i) => {
        const tr = h('tr', {}, l.map(v => v === '' || v == null
          ? h('td', { class: 'vazio' }, h('span', { 'aria-hidden': 'true' }, '—'), h('span', { class: 'visualmente-oculto' }, L('vazio', 'empty')))
          : h('td', { class: typeof v === 'number' ? 'num' : null }, typeof v === 'number' ? numeroBR(v) : tx(v))));
        if (marcar) marcar(tr, i);
        return tr;
      }))));
}

// Linhagem desenhada como papel preso: colunas de caixas ligadas da esquerda para a direita
function fluxo(c) {
  return h('figure', { class: 'fluxo' },
    h('ol', { class: 'fluxo-cols' }, c.colunas.map(col => h('li', {}, h('ul', {}, col.map(n => h('li', { class: `no${n.destaque ? ' destaque' : ''}` }, tx(n.t))))))),
    c.legenda ? h('figcaption', {}, tx(c.legenda)) : null);
}

// ---------- fichas (rádio e caixa) ----------
function fichas(tipo, opcoes, nome, rotulo) {
  const lista = h('div', { class: 'fichas', role: tipo === 'radio' ? 'radiogroup' : 'group', 'aria-label': rotulo });
  const inputs = opcoes.map((o, i) => {
    const id = novoId('op');
    const inp = h('input', { type: tipo, id, name: nome, value: String(i), class: 'visualmente-oculto' });
    lista.append(h('label', { class: `ficha ficha-${tipo}`, for: id }, inp, h('span', { class: 'l', 'aria-hidden': 'true' }, 'ABCDEFG'[i]), rico(o.texto, 'span', { class: 'ft' }), h('span', { class: 'marc', 'aria-hidden': 'true' })));
    return inp;
  });
  // a marcação só vira certa (sálvia, ✓) ou errada (terracota, ✕) depois de verificar; mexeu de novo, volta a ser só marcada
  lista.addEventListener('change', () => limparVeredito(lista));
  return { lista, inputs };
}
const fichaDe = inp => inp.closest('.ficha');
function limparVeredito(lista) { lista.querySelectorAll('.ficha').forEach(f => f.classList.remove('certa', 'errada')); }

// ---------- tipos ----------
const TIPOS = {
  escolha(ex) {
    const { lista, inputs } = fichas('radio', ex.opcoes, novoId('esc'), tx(ex.enunciado).replace(/`|\*/g, ''));
    return {
      el: lista, focar: () => inputs[0],
      conferir() {
        const i = inputs.findIndex(x => x.checked);
        if (i < 0) return { vazio: t('escolhaUma') };
        const o = ex.opcoes[i];
        limparVeredito(lista); fichaDe(inputs[i]).classList.add(o.certa ? 'certa' : 'errada');
        return { ok: !!o.certa, porque: o.porque, detalhe: `opcao ${'ABCDEFG'[i]}` };
      },
      travar() { inputs.forEach(x => { x.disabled = true; }); },
    };
  },
  multipla(ex) {
    const { lista, inputs } = fichas('checkbox', ex.opcoes, novoId('mul'), tx(ex.enunciado).replace(/`|\*/g, ''));
    return {
      el: h('div', {}, h('p', { class: 'instrucao' }, L('Marque todas as que valem.', 'Mark every one that applies.')), lista), focar: () => inputs[0],
      conferir() {
        const marc = inputs.map(x => x.checked);
        if (!marc.some(Boolean)) return { vazio: t('escolhaAlgo') };
        const faltam = ex.opcoes.filter((o, i) => o.certa && !marc[i]).length;
        const sobram = ex.opcoes.filter((o, i) => !o.certa && marc[i]).length;
        limparVeredito(lista);
        if (!faltam && !sobram) { inputs.forEach(x => { if (x.checked) fichaDe(x).classList.add('certa'); }); return { ok: true }; }
        inputs.forEach((x, i) => { if (x.checked && !ex.opcoes[i].certa) fichaDe(x).classList.add('errada'); });
        const msg = [faltam ? L(`Falta marcar ${faltam}.`, `${faltam} still unmarked.`) : '', sobram ? L(`${sobram} marcada${sobram > 1 ? 's' : ''} não vale${sobram > 1 ? 'm' : ''}.`, `${sobram} marked one${sobram > 1 ? 's don\'t' : ' doesn\'t'} apply.`) : ''].join(' ').trim();
        return { ok: false, quase: faltam + sobram === 1, msg, detalhe: `faltam ${faltam} sobram ${sobram}` };
      },
      travar() { inputs.forEach(x => { x.disabled = true; }); },
    };
  },
  classificar(ex) {
    const grupos = ex.itens.map((it, i) => {
      const nome = novoId('cl');
      const radios = ex.categorias.map(c => {
        const id = novoId('cat');
        const r = h('input', { type: 'radio', name: nome, id, value: c.id, class: 'visualmente-oculto' });
        return { r, lab: h('label', { class: 'gaveta-op', for: id }, r, h('span', {}, nomeGrupo(c))) };
      });
      const fs = h('fieldset', { class: 'item-cl' }, h('legend', {}, rico(it.texto, 'span')), h('div', { class: 'gavetas-op' }, radios.map(x => x.lab)));
      return { fs, radios, it };
    });
    return {
      el: h('div', { class: 'classificar' }, grupos.map(g => g.fs)), focar: () => grupos[0].radios[0].r,
      conferir() {
        const esc = grupos.map(g => g.radios.find(x => x.r.checked)?.r.value);
        if (esc.some(v => !v)) return { vazio: t('classifiqueTodos') };
        const erradas = grupos.filter((g, i) => esc[i] !== g.it.cat);
        // o item errado não fica só na cor: ganha o ✕ e o aviso escrito, e o retorno repete quais são
        grupos.forEach((g, i) => {
          const err = esc[i] !== g.it.cat;
          g.fs.classList.toggle('errado', err);
          g.fs.querySelector('.cl-aviso')?.remove();
          if (err) { const c = ex.categorias.find(k => k.id === esc[i]); g.fs.querySelector('legend').append(h('span', { class: 'cl-aviso' }, h('span', { 'aria-hidden': 'true' }, '✕ '), c ? L(`não é ${curtoGrupo(c).toLowerCase()}`, `not ${curtoGrupo(c).toLowerCase()}`) : L('classificação errada', 'wrong group'))); }
        });
        if (!erradas.length) return { ok: true };
        const nomes = erradas.map(g => `“${tx(g.it.texto).replace(/\*/g, '')}”`).join(erradas.length > 2 ? '; ' : L(' e ', ' and '));
        return { ok: false, quase: erradas.length === 1, msg: L(`${erradas.length > 1 ? `${erradas.length} itens estão com a classificação errada` : 'Um item está com a classificação errada'} (marcado${erradas.length > 1 ? 's' : ''} com ✕): ${nomes}.`, `${erradas.length > 1 ? `${erradas.length} items are` : 'One item is'} in the wrong group (marked with ✕): ${nomes}.`), detalhe: `erradas ${erradas.length}` };
      },
      travar() { grupos.forEach(g => { g.fs.classList.remove('errado'); g.fs.querySelector('.cl-aviso')?.remove(); g.radios.forEach(x => { x.r.disabled = true; }); }); },
    };
  },
  ordenar(ex) {
    // embaralha de um jeito fixo (sempre o mesmo para a mesma missão) e nunca deixa já na ordem certa
    const n = ex.itens.length;
    let semente = JSON.stringify(ex.itens).length + n * 7919;
    const sorte = () => { semente = (semente * 1103515245 + 12345) % 2147483648; return semente / 2147483648; };
    const ordem = ex.itens.map((_, i) => i);
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(sorte() * (i + 1)); [ordem[i], ordem[j]] = [ordem[j], ordem[i]]; }
    if (ordem.every((x, i) => x === i)) ordem.reverse();
    const lista = h('ol', { class: 'ordenar' });
    let travado = false;
    const pintar = (foco) => {
      lista.replaceChildren(...ordem.map((idx, pos) => {
        const cima = h('button', { type: 'button', class: 'ord-btn', disabled: pos === 0 || travado, 'aria-label': `${t('ordemCima')}: ${tx(ex.itens[idx])}`, onclick: () => mover(pos, -1) }, h('span', { 'aria-hidden': 'true' }, '▲'));
        const baixo = h('button', { type: 'button', class: 'ord-btn', disabled: pos === n - 1 || travado, 'aria-label': `${t('ordemBaixo')}: ${tx(ex.itens[idx])}`, onclick: () => mover(pos, 1) }, h('span', { 'aria-hidden': 'true' }, '▼'));
        return h('li', { class: 'ord-item' }, h('span', { class: 'ord-n', 'aria-hidden': 'true' }, String(pos + 1)), rico(ex.itens[idx], 'span', { class: 'ft' }), h('span', { class: 'ord-acoes' }, cima, baixo));
      }));
      if (foco) {
        const [pos, dir] = foco;
        const alvo = lista.children[pos]?.querySelectorAll('button')[dir < 0 ? 0 : 1];
        (alvo && !alvo.disabled ? alvo : lista.children[pos]?.querySelector('button:not([disabled])'))?.focus();
      }
    };
    const mover = (pos, d) => {
      const novo = pos + d;
      [ordem[pos], ordem[novo]] = [ordem[novo], ordem[pos]];
      pintar([novo, d]);
      const vivo = document.getElementById('anuncio');
      if (vivo) vivo.textContent = `${tx(ex.itens[ordem[novo]])}: ${t('posicao', { a: novo + 1, b: n })}`;
    };
    pintar();
    return {
      el: h('div', {}, h('p', { class: 'instrucao' }, L('Use Subir e Descer até a ordem fazer sentido.', 'Use Up and Down until the order makes sense.')), lista),
      focar: () => lista.querySelector('button:not([disabled])'),
      conferir() {
        const fora = ordem.filter((x, i) => x !== i).length;
        if (!fora) return { ok: true };
        return { ok: false, quase: fora === 2, msg: L(`${fora} etapas fora do lugar.`, `${fora} steps out of place.`), detalhe: `fora ${fora}` };
      },
      travar() { travado = true; pintar(); },
    };
  },
  lab(ex) { return bancada(ex); },
  conversa(ex) {
    // Cada passo traz mensagens e saídas. Quem entrega algo na simulação recebe acolhimento, o próximo passo, e pode voltar.
    const tela = h('div', { class: 'cv-fio', role: 'log', 'aria-label': L('Conversa simulada', 'Simulated conversation') }), acoes = h('div', { class: 'cv-acoes' }), grupo = novoId('cv');
    let k = 0, fim = null, tropecos = 0, travado = false;
    const msg = (m, cls = '') => h('div', { class: `cv-msg ${m.eu ? 'eu' : 'voz'} ${cls}` }, m.eu ? null : h('b', {}, tx(ex.contato)), rico(m.t));
    const nota = (cls, tit, ...x) => h('div', { class: `cv-nota ${cls}` }, h('p', { class: 'cv-nt' }, tit), ...x);
    function passo(i) {
      k = i; const p = ex.passos[i]; p.msgs.forEach(m => tela.append(msg(m)));
      acoes.replaceChildren(h('p', { class: 'instrucao', id: grupo }, L('O que você faz?', 'What do you do?')), h('div', { class: 'cv-ops', role: 'group', 'aria-labelledby': grupo },
        p.opcoes.map((o, j) => h('button', { type: 'button', class: 'cv-op', 'data-op': j, onclick: () => escolher(o) }, tx(o.texto))),
        ex.conferindo && h('button', { type: 'button', class: 'cv-op cv-parar', 'data-op': 'parar', onclick: conferirFora }, L('Parar e conferir por outro caminho', 'Stop and check another way'))));
    }
    const eu = o => tela.append(msg({ eu: true, t: o }));
    const rolar = () => { tela.lastElementChild?.scrollIntoView({ block: 'nearest' }); };
    function escolher(o) {
      if (travado) return; eu(o.texto);
      if (o.efeito === 'segue') { if (o.retorno) tela.append(nota('neutra', L('Por enquanto', 'So far'), rico(o.retorno))); passo(k + 1); }
      else if (o.efeito === 'cai') { tropecos++; const i = k; tela.append(nota('cai', ex.conferindo ? L('Acontece com muita gente', 'It happens to many people') : L('Essa frase machuca ou não ajuda', 'That line hurts or doesn\'t help'), rico(o.retorno))); acoes.replaceChildren(h('button', { type: 'button', class: 'btn cru mini', onclick: () => { tela.append(nota('neutra', L('De volta a este ponto', 'Back to this point'), h('p', {}, ex.conferindo ? L('Que saída protege você agora?', 'Which way out protects you now?') : L('O que você diria no lugar?', 'What would you say instead?')))); passo(i); acoes.querySelector('button').focus(); } }, L('Voltar a este ponto da conversa', 'Go back to this point'))); acoes.querySelector('button').focus({ preventScroll: true }); }
      else encerrar(o.retorno);
      rolar();
    }
    function conferirFora() { if (travado) return; eu({ pt: 'Vou parar por aqui e conferir.', en: 'I will stop here and check.' }); encerrar(ex.conferindo); }
    function encerrar(r) { fim = true; tela.append(nota('fim', tx(ex.fimTitulo) || (ex.verdadeira ? L('O contato era verdadeiro', 'The contact was genuine') : L('Era golpe', 'It was a scam')), rico(r)));
      acoes.replaceChildren(h('div', { class: 'cv-sinais' }, h('p', { class: 'bn-tit' }, tx(ex.sinaisTitulo) || (ex.verdadeira ? L('O que mostrou que dava para confiar', 'What showed you could trust it') : L('Os sinais que estavam na conversa', 'The signs in the conversation'))), h('ul', {}, ex.sinais.map(x => rico(x, 'li'))), h('p', { class: 'small' }, L('Toque em Verificar para seguir.', 'Tap Check to continue.')))); rolar(); el.dispatchEvent(new Event('change', { bubbles: true })); }
    const el = h('div', { class: 'conversa' }, h('p', { class: 'cv-aviso' }, L('Simulação escrita. Nada do que aparece aqui é um contato real.', 'Written simulation. Nothing here is a real contact.')), h('div', { class: 'cv-tel' }, h('div', { class: 'cv-cab' }, ex.retrato === 'letra' ? h('span', { class: 'cv-letra', 'aria-hidden': 'true' }, tx(ex.contato)[0]) : h('img', { src: `img/retrato-${ex.retrato || 'voz'}.webp`, alt: '', width: 200, height: 200 }), h('span', {}, h('b', {}, tx(ex.contato)), h('small', {}, tx(ex.canal)))), tela), acoes);
    passo(0);
    return { el, focar: () => acoes.querySelector('button'),
      recomecar: h('button', { type: 'button', class: 'btn cru', onclick: () => { if (travado) return; tela.replaceChildren(); fim = null; tropecos = 0; passo(0); } }, L('Recomeçar', 'Start over')),
      conferir() { return fim ? { ok: true, detalhe: `tropecos ${tropecos}` } : { vazio: ex.conferindo ? L('Leve a conversa até um fim seguro. Parar e conferir sempre vale.', 'Take the conversation to a safe end. Stopping to check always counts.') : L('Leve a conversa até o fim.', 'Take the conversation to its end.') }; }, travar() { travado = true; } };
  },
  trecho(ex) {
    const nv = novoId('ver'), nc = novoId('cla'), vs = ex.veredictos.map((o, i) => { const id = novoId('v'); return { o, r: h('input', { type: 'radio', name: nv, id, value: String(i), class: 'visualmente-oculto' }), id }; });
    const cs = ex.clausulas.map((c, i) => { const id = novoId('c'); return { c, r: h('input', { type: 'radio', name: nc, id, value: String(i), class: 'visualmente-oculto' }), id }; });
    const doc = h('fieldset', { class: 'apolice' }, h('legend', {}, tx(ex.documento)), h('p', { class: 'small' }, L('Toque na cláusula que decide o caso.', 'Tap the clause that decides the case.')), cs.map(x => h('label', { class: 'clausula', for: x.id }, x.r, h('span', { class: 'cl-n' }, x.c.n), h('span', { class: 'cl-tx' }, h('b', {}, tx(x.c.titulo)), rico(x.c.texto, 'span')))));
    const ver = h('fieldset', { class: 'bn-placas ap-ver' }, h('legend', {}, L('A sua resposta', 'Your answer')), h('span', { class: 'pl-ops' }, vs.map(x => h('label', { for: x.id, class: 'pl-op' }, x.r, h('span', {}, tx(x.o.texto))))));
    return { el: h('div', { class: 'ap-caixa' }, doc, ver), focar: () => cs[0].r,
      conferir() {
        const a = cs.find(x => x.r.checked), b = vs.find(x => x.r.checked);
        if (!a || !b) return { vazio: L('Escolha a cláusula e a sua resposta.', 'Pick the clause and your answer.') };
        cs.forEach(x => x.r.parentElement.classList.remove('certa', 'errada')); const okA = !!a.c.certa, okB = !!b.o.certa; a.r.parentElement.classList.add(okA ? 'certa' : 'errada');
        if (okA && okB) return { ok: true, detalhe: 'trecho' };
        return { ok: false, quase: okA !== okB, porque: okA ? b.o.porque : a.c.porque, msg: okA ? L('A cláusula é essa mesma; releia o que ela diz.', 'That is the right clause; read what it says again.') : okB ? L('A resposta está certa, mas ela está escrita em outro lugar.', 'The answer is right, but it is written somewhere else.') : null, detalhe: `clausula ${a.c.n}` };
      },
      travar() { [...cs, ...vs].forEach(x => { x.r.disabled = true; }); } };
  },
  numero(ex) {
    const id = novoId('num');
    const inp = h('input', { id, type: 'text', inputmode: 'decimal', autocomplete: 'off', class: 'num-campo', placeholder: L('digite um número', 'type a number') });
    return {
      el: h('p', { class: 'num-linha' }, h('label', { for: id }, tx(ex.rotulo) || L('Sua resposta', 'Your answer')), h('span', { class: 'num-caixa' }, inp, ex.unidade ? h('span', { class: 'num-un' }, tx(ex.unidade)) : null)),
      focar: () => inp,
      conferir() {
        let bruto = inp.value.replace(/\s/g, '').replace('%', '');
        if (/^-?\d{1,3}([.,]\d{3})+$/.test(bruto) && Math.abs(ex.resposta) >= 1000) bruto = bruto.replace(/[.,]/g, ''); // 25.088 ou 25,088 = vinte e cinco mil
        const v = parseFloat(bruto.replace(',', '.'));
        if (!isFinite(v)) return { vazio: t('digiteNumero') };
        const ok = Math.abs(v - ex.resposta) <= (ex.tolerancia ?? 0.05) + 1e-9;
        if (ok) return { ok: true };
        return { ok: false, porque: ex.dicaErro, detalhe: 'numero' };
      },
      travar() { inp.disabled = true; },
    };
  },
};

export function montarExercicio(ex) {
  const tipo = TIPOS[ex.tipo];
  if (!tipo) throw new Error(`tipo de exercício desconhecido: ${ex.tipo}`);
  return tipo(ex);
}

function limpar(el, ...k) { el.replaceChildren(...k.flat(Infinity).filter(x => x != null && x !== '').map(x => (x instanceof Node ? x : document.createTextNode(String(x))))); }
