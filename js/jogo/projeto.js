// Hedgehog.risk: projeto final, "A rede da vila". Escolhe-se um caso e monta-se o plano de proteção dele em nove passos sem dica:
// riscos (25), proteções (30), reação (30, essencial) e clareza (15). No meio acontece algo que não estava na lista.
// No fim, o parecer por dimensão e uma folha com o plano, o risco que sobra e as palavras de quem fez, para baixar ou imprimir.
// Aprovado, entra em missoes['projeto-final'] = { concluida, nota }.
import { t, tx, L } from './i18n.js';
import { h, rico, ricoBlocos, fala, anunciar, limpar, rodape, mundo } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { contexto, montarExercicio } from './exercicios.js';
import { reais } from './bancada.js';
import { MODELOS } from './contas.js';
import { guia } from './mascote.js';
import { som } from './sons.js';
import { ev } from './metricas.js';
import { totalFeitas, proximaMissao } from './progresso.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

const DIM = () => ({ riscos: L('Riscos e prioridades', 'Risks and priorities'), protecoes: L('Proteções e custo', 'Protections and cost'), reacao: L('Reação', 'Response'), clareza: L('Clareza do plano', 'Clarity of the plan') });
const ROT = { lab: ['simulação', 'simulation'], conversa: ['conversa', 'conversation'], trecho: ['apólice', 'policy'], ordenar: ['ordem', 'order'], classificar: ['separar', 'sort'], numero: ['conta', 'sum'] };
const marca = d => (d.lab ? h('small', {}, L(...ROT[d.lab.tipo])) : null);
const semNegrito = x => x.replace(/\*\*/g, '');

export function telaProjeto(C, raiz) {
  const P = C.projeto, N = P.passos;
  if (totalFeitas(C) < C.ordem.length) { fechado(C, raiz); return; }
  const F = abrirFoco(raiz, { rotuloFechar: L('Fechar o projeto', 'Close the project') });
  const G = guia(limpar, rico), dizer = G.dizer; F.lado.append(G.el);
  const escolhas = [], antes = idsGanhas(C, E.estado()); let i = -1, caso = P.casos[0], D9 = caso.decisoes;
  const foco = () => { F.corpo.querySelector('h1').focus({ preventScroll: true }); scrollTo({ top: 0 }); };
  function abertura() {
    F.progresso(0, { atual: 0, total: N });
    const ops = h('fieldset', { class: 'comunidades' }, h('legend', {}, L('Escolha quem você vai proteger', 'Choose who you will protect')), P.casos.map((c, k) => { const r = h('input', { type: 'radio', name: 'caso', id: `caso-${k}`, class: 'visualmente-oculto', onchange: () => { caso = c; D9 = c.decisoes; pintaPassos(); } }); r.checked = c === caso; return h('label', { for: `caso-${k}`, class: 'comu' }, r, h('span', {}, h('img', { src: `img/${c.img}.webp`, alt: '', width: 560, height: 509 }), h('b', {}, tx(c.nome)), h('small', {}, tx(c.resumo)))); }));
    const passos = h('ol', { class: 'pf-passos' }), pintaPassos = () => passos.replaceChildren(...D9.map(d => h('li', {}, tx(d.tema), marca(d)))); pintaPassos();
    limpar(F.corpo).append(h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, tx(P.titulo)), fala('zila', rico(P.cenario)), ops,
      h('section', { class: 'ideia' }, h('h2', {}, L('Como funciona', 'How it works')), ricoBlocos(P.como), passos));
    dizer(L('Agora quem segura os fios é você. Eu fico olhando, com um olho só.', 'Now you hold the threads. I\'ll watch, with one eye open.')); G.reagir('feliz');
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn vermelho', onclick: () => { i = 0; passo(); } }, L('Começar o projeto', 'Start the project'))); foco();
  }
  function passo() {
    F.progresso(i / N, { atual: i + 1, total: N }); F.pedirConfirmacao(true); G.reagir(null);
    const d = D9[i], x = montarExercicio(d.lab || { tipo: 'escolha', enunciado: d.enunciado, opcoes: d.opcoes });
    const aviso = h('p', { class: 'retorno aviso', hidden: true, role: 'status' });
    limpar(F.corpo).append(h('p', { class: 'kicker' }, `${tx(caso.nome)} · ${tx(d.tema)}`), rico(d.enunciado, 'h1', { tabindex: '-1' }), (d.contexto || d.lab?.contexto || []).map(contexto), x.el, aviso);
    dizer(d.surpresa ? L('Isto não estava na lista. Respire: o que protege as pessoas primeiro?', 'This wasn\'t on the list. Breathe: what protects people first?') : d.lab?.tipo === 'lab' ? L('Quando as metas estiverem marcadas, registre.', 'When the goals are ticked, record it.') : d.essencial ? L('Este passo é essencial. Pare, confira e só depois registre.', 'This step is essential. Stop, check and only then record.') : L('Pense em quem vai viver com essa decisão.', 'Think of the people who will live with this decision.'));
    limpar(F.botoes).append(x.recomecar || null, h('button', { type: 'button', class: 'btn vermelho', onclick: () => {
      const r = x.conferir();
      if (r.vazio) { aviso.hidden = false; aviso.textContent = r.vazio; return; }
      // na conversa, chegar a um fim seguro sem entregar nada é o que vale; quem tropeça aprende no parecer
      const ok = !!r.ok && !(d.lab?.tipo === 'conversa' && /tropecos [1-9]/.test(r.detalhe || ''));
      escolhas[i] = d.lab ? { ok, v: x.valores?.() } : [...F.corpo.querySelectorAll('.ficha input')].findIndex(y => y.checked);
      i++; i < N ? passo() : parecer();
    } }, L('Registrar', 'Record'))); foco();
  }
  function relatorio() {
    const k = D9.findIndex(d => d.lab?.modelo === 'trama'), c = D9[k].lab.cenario, v = escolhas[k].v, o = MODELOS.trama(c, v);
    const fios = c.fios.filter(f => f.fixo || v[`f_${f.id}`]).map(f => [tx(f.nome), tx(c.apoios[f.apoio]), c.ameacas.filter(a => f.segura.includes(a.id)).map(a => tx(a.nome)).join(', '), f.custo ? reais(f.custo) : L('sem custo', 'no cost')]);
    const cab = [L('Proteção', 'Protection'), L('Depende de', 'Depends on'), L('Segura', 'Holds'), L('Custo', 'Cost')];
    const acoes = tx(P.primeiras).split('\n'), sobra = D9.filter(d => d.dimensao === 'clareza').map(d => semNegrito(tx(d.opcoes[escolhas[D9.indexOf(d)]].texto)));
    const txt = h('textarea', { id: 'pf-tx', rows: '4', maxlength: '900' }), eco = h('p', { class: 'ft-fala' }); txt.addEventListener('input', () => { eco.textContent = txt.value; });
    const baixar = () => { const l = [`# ${tx(P.titulo)}: ${tx(caso.nome)}`, '', `| ${cab.join(' | ')} |`, `|${cab.map(() => '---').join('|')}|`, ...fios.map(d => `| ${d.join(' | ')} |`), '', `${L('Gasto', 'Spending')}: ${reais(o.gasto)}`, '', `## ${L('Primeiras ações', 'First actions')}`, ...acoes.map((x, n) => `${n + 1}. ${x}`), '', `## ${L('Ensaio e risco que sobra', 'Rehearsal and remaining risk')}`, ...sobra.map(x => `- ${x}`), '', txt.value.trim()];
      const u = URL.createObjectURL(new Blob([l.join('\n')], { type: 'text/markdown;charset=utf-8' })), a = h('a', { href: u, download: L('rede-da-vila.md', 'village-net.md') }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 4000); };
    return [h('section', { class: 'papel folha-plano' }, h('p', { class: 'ft-tit' }, `${tx(P.titulo)}: ${tx(caso.nome)}`), h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('As proteções do plano', 'The plan\'s protections') }, h('table', { class: 'tab-papel tab-texto' }, h('thead', {}, h('tr', {}, cab.map(x => h('th', { scope: 'col' }, x)))), h('tbody', {}, fios.map(d => h('tr', {}, d.map((x, j) => h(j ? 'td' : 'th', j ? { 'data-rot': cab[j] } : { scope: 'row' }, x))))))),
      h('p', {}, L(`Gasto do plano: ${reais(o.gasto)}. Valores de estudo.`, `Plan spending: ${reais(o.gasto)}. Study amounts.`)), h('h2', {}, L('Primeiras ações', 'First actions')), h('ol', {}, acoes.map(x => h('li', {}, x))), h('h2', {}, L('Ensaio e risco que sobra', 'Rehearsal and remaining risk')), h('ul', {}, sobra.map(x => h('li', {}, x))), eco),
    h('div', { class: 'pf-escreve' }, h('label', { for: 'pf-tx' }, L('Explique o plano com as suas palavras (opcional, só entra na folha, fica no seu aparelho):', 'Explain the plan in your own words (optional, only goes on the sheet, stays on your device):')), txt, h('div', { class: 'acoes' }, h('button', { type: 'button', class: 'btn amarelo', onclick: baixar }, L('Baixar o plano', 'Download the plan')), h('button', { type: 'button', class: 'btn cru', onclick: () => print() }, L('Imprimir', 'Print'))))];
  }
  function parecer() {
    F.progresso(1, { atual: N, total: N, fim: true, concluido: L('Rede entregue', 'Net delivered') }); F.pedirConfirmacao(false);
    const max = d => d.pontos || Math.max(...d.opcoes.map(o => o.pontos)), pts = (d, k) => (d.lab ? (escolhas[k].ok ? d.pontos : 0) : d.opcoes[escolhas[k]].pontos);
    const nota = D9.reduce((s, d, k) => s + pts(d, k), 0), essenciais = D9.every((d, k) => !d.essencial || pts(d, k) === max(d)), ok = nota >= P.minimo && essenciais;
    ev('resposta', { licao: 'projeto-final', acertou: ok, detalhe: `nota ${nota}` });
    if (ok) { const m = E.missao('projeto-final'); m.nota = Math.max(m.nota || 0, nota); E.concluirMissao('projeto-final'); E.registrarAtividade(); E.salvar(); som.fim(); }
    G.reagir(ok ? 'feliz' : 'preocupa');
    const novas = novasDesde(C, E.estado(), antes), D = DIM();
    limpar(F.corpo).append(h('p', { class: 'kicker' }, `${t('projeto')} · ${tx(caso.nome)}`), h('h1', { tabindex: '-1' }, ok ? L('A rede segurou!', 'The net held!') : L('Quase: um fio ainda está solto', 'Almost: one thread is still loose')),
      h('p', { class: 'fim-xp' }, L(`Nota: ${nota} de 100 (mínimo ${P.minimo})`, `Score: ${nota} out of 100 (minimum ${P.minimo})`)),
      essenciais ? null : fala('zila', h('p', {}, L('Um passo essencial não passou. Na hora do aperto, reagir bem não se compensa com outros acertos: veja os marcados abaixo e refaça.', 'An essential step didn\'t pass. When things go wrong, a good response isn\'t offset by other right answers: see the ones marked below and redo.'))), avisoNovas(novas),
      h('ul', { class: 'rubrica' }, Object.keys(D).map(dim => { const ds = D9.map((d, k) => [d, k]).filter(([d]) => d.dimensao === dim); return h('li', {}, h('span', {}, D[dim]), h('b', {}, `${ds.reduce((s, [d, k]) => s + pts(d, k), 0)}/${ds.reduce((s, [d]) => s + max(d), 0)}`)); })),
      ok ? relatorio() : null,
      h('ol', { class: 'parecer' }, D9.map((d, k) => { const p = pts(d, k), m = max(d); return h('li', { class: p === m ? 'cheio' : 'parcial' }, h('p', { class: 'par-tit' }, h('b', {}, tx(d.tema), d.essencial ? h('small', {}, L(' (essencial)', ' (essential)')) : null), h('span', {}, `${p === m ? '✓ ' : '✕ '}${p}/${m}`)), rico(d.lab ? (p === m ? d.porque_ok : d.porque_nao) : d.opcoes[escolhas[k]].porque)); })));
    dizer(ok ? L('Dona Zilá e Nico aprovaram. Que tal preencher agora o seu Plano de bolso?', 'Dona Zilá and Nico approve. How about filling in your own Pocket plan now?') : L('Leia o parecer de cada passo e tente de novo. Vale a melhor nota.', 'Read the verdict on each step and try again. Your best score counts.'));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn cru', onclick: () => { escolhas.length = 0; abertura(); } }, L('Refazer', 'Redo')), ok ? h('a', { class: 'btn vermelho', href: '#/certificado' }, t('certificado')) : null);
    foco(); anunciar(F.corpo.querySelector('h1').textContent);
  }
  abertura();
}

function fechado(C, raiz) {
  const P = C.projeto, falta = C.ordem.length - totalFeitas(C), prox = proximaMissao(C);
  limpar(raiz).append(h('div', { class: 'pagina' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('section', { class: 'papel' }, h('div', { class: 'cena-topo' }, mundo(10, 'aberto')), h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, tx(P.titulo)),
    h('p', { class: 'lead' }, L(`Abre quando as ${C.ordem.length} missões estiverem prontas. ${falta === 1 ? 'Falta 1' : `Faltam ${falta}`}.`, `Opens when all ${C.ordem.length} missions are done. ${falta} to go.`)), fala('zila', rico(P.cenario)),
    prox ? h('p', { class: 'acoes' }, h('a', { class: 'btn vermelho', href: `#/missao/${prox}` }, t('continuar'))) : null), rodape()));
  raiz.querySelector('h1').focus();
}
