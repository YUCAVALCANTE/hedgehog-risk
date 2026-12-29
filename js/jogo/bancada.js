// Hedgehog.risk: a bancada, um quadro de alfinetes e fios que responde na hora. À esquerda, o que se mexe; à direita, o quadro.
// Tudo o que o desenho mostra também está escrito numa lista ou tabela: o quadro nunca é a única fonte.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, rico } from './ui.js';
import { MODELOS, cumpre, inicial, arred } from './contas.js';
let serie = 0;
export const num = (x, c = 0) => new Intl.NumberFormat(getLang() === 'en' ? 'en-GB' : 'pt-BR', { minimumFractionDigits: 0, maximumFractionDigits: c }).format(arred(x, c));
export const reais = x => `R$\u00a0${num(x, Math.abs(x % 1) > .004 ? 2 : 0)}`;
const CORES = ['verm', 'petr', 'amar', 'cru', 'verd', 'laranj'];
const TRACO = ['', '10 5', '3 5', '16 4 3 4', '6 3', '1 5']; // cada fio tem cor e traço
// no celular o quadro é mais estreito, para as letras não encolherem
const estreito = () => innerWidth < 620, largura = () => (estreito() ? 400 : 560);
const alfinete = (x, y, cor, r = 8) => s('g', {}, s('circle', { cx: x + 3, cy: y + 5, r, class: 'q-sombra' }), s('circle', { cx: x, cy: y, r, class: `q-pino ${cor}` }), r > 10 ? null : s('circle', { cx: x - r * .3, cy: y - r * .35, r: r * .28, class: 'q-brilho' }));
const linhas = (txt, max) => { const o = ['']; for (const p of txt.split(' ')) { if ((o.at(-1) + ' ' + p).trim().length > max && o.at(-1)) o.push(p); else o[o.length - 1] = (o.at(-1) + ' ' + p).trim(); } return o.slice(0, 3); };
const texto = (x, y, txt, cls, max = 18) => { const ls = linhas(txt, max); return s('text', { x, y: y - (ls.length - 1) * 9.5, class: cls }, ls.map((l, i) => s('tspan', { x, dy: i ? 19 : 0 }, l))); };
const quadro = (w, alt, rot, ...f) => h('div', { class: 'quadro' }, s('svg', { viewBox: `0 0 ${w} ${alt}`, role: 'img', 'aria-label': rot }, f));
const linhaCaixa = (rot, val, cls) => h('div', { class: `cx-linha ${cls || ''}` }, h('dt', {}, rot), h('dd', {}, val));
const tabela = (leg, cab, ls) => h('details', { class: 'gr-tab' }, h('summary', {}, L('Ver em tabela', 'See as a table')), h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': leg }, h('table', { class: 'tab-papel' }, h('thead', {}, h('tr', {}, cab.map(x => h('th', { scope: 'col' }, x)))), h('tbody', {}, ls.map(l => h('tr', {}, l.map((x, i) => h(i ? 'td' : 'th', i ? {} : { scope: 'row' }, x))))))));

// três linhas com valores redondos (0, 5 mil, 10 mil…)
function eixo(max, y, W) {
  const p = 10 ** Math.floor(Math.log10(max / 2)), passo = [5, 2.5, 2, 1].map(k => k * p).find(k => k * 2 <= max) || p, rot = v => (v === 0 ? '0' : max < 2000 ? num(v) : num(v / 1000, 1) + (getLang() === 'en' ? 'k' : ' mil'));
  const vs = []; for (let v = 0; v <= max * .99 && vs.length < 5; v += passo) vs.push(v);
  return vs.map(v => [s('path', { d: `M76 ${y(v)}H${W - 16}`, class: 'q-eixo' }), s('text', { x: 70, y: y(v) + 5, class: 'q-num dir' }, rot(v))]);
}
const VISTAS = {
  trama(c, o) {
    const W = largura(), am = c.ameacas, ap = [...new Set(c.fios.map(f => f.apoio))], H = Math.max(am.length, ap.length) * 74 + 46;
    const ya = i => 40 + (i + .5) * (H - 60) / am.length, yp = i => 40 + (i + .5) * (H - 60) / ap.length, xA = estreito() ? 246 : 390, xP = estreito() ? 142 : 168, letras = estreito() ? 13 : 15;
    const cor = f => CORES[c.fios.indexOf(f) % 6], ativos = c.fios.filter(f => o.ativos.includes(f.id));
    const fios = ativos.flatMap((f, i) => { const cai = o.caidos.includes(f.id), y1 = yp(ap.indexOf(f.apoio)); return f.segura.map(id => { const n2 = am.findIndex(a => a.id === id), y2 = ya(n2), d = (i % 3 - 1) * 5, fim = (xA - xP) * .34;
      return cai ? s('path', { d: `M${xP} ${y1}q${fim * .6} ${4 + n2 * 9} ${fim} ${26 + n2 * 12}`, class: `q-fio ${cor(f)} solto` }) : s('g', {}, s('path', { d: `M${xP + 3} ${y1 + 6}L${xA + 3} ${y2 + 6}`, class: 'q-fsombra' }), [-3, 0, 3].map(k => s('path', { d: `M${xP} ${y1 + k + d}L${xA} ${y2 - k + d}`, class: `q-fio ${cor(f)}`, 'stroke-dasharray': k ? null : null }))); }); });
    const des = quadro(W, H, L(`Quadro com ${ativos.length} fios esticados. ${o.seguras} de ${am.length} ameaças seguras. A lista abaixo diz o mesmo.`, `Board with ${ativos.length} threads stretched. ${o.seguras} of ${am.length} threats held. The list below says the same.`),
      s('text', { x: xP, y: 20, class: 'q-cab dir' }, estreito() ? L('Apoio', 'Anchor') : L('Onde o fio se apoia', 'Where the thread is anchored')), s('text', { x: xA, y: 20, class: 'q-cab' }, estreito() ? L('Ameaça', 'Threat') : L('O que pode acontecer', 'What can happen')),
      fios, ap.map((a, i) => [alfinete(xP, yp(i), o.queda === a ? 'caiu' : 'metal', 9), texto(xP - 18, yp(i) + 5, tx(c.apoios[a]), `q-tx dir${o.queda === a ? ' riscado' : ''}`, estreito() ? 11 : letras)]),
      am.map((a, i) => [alfinete(xA, ya(i), o[`s_${a.id}`] ? 'verd' : 'verm', 11), s('text', { x: xA, y: ya(i) + 4.5, class: 'q-sinal' }, o[`s_${a.id}`] ? '✓' : '!'), texto(xA + 20, ya(i) + 5, tx(a.nome), 'q-tx', letras)]));
    const lista = h('ul', { class: 'tr-lista', 'aria-label': L('Ameaças, perda possível e o que segura cada uma', 'Threats, possible loss and what holds each one') }, am.map(a => { const fs = ativos.filter(f => f.segura.includes(a.id)), n = o[`a_${a.id}`];
      return h('li', { class: o[`s_${a.id}`] ? 'ok' : 'nao' }, h('b', {}, tx(a.nome), a.perda ? h('small', {}, reais(a.perda), h('span', { class: 'visualmente-oculto' }, L(' de perda possível', ' of possible loss'))) : null), h('span', {}, fs.length ? `${fs.map(f => tx(f.nome) + (o.caidos.includes(f.id) ? L(' (caiu)', ' (failed)') : '')).join(', ')}. ${n === 1 ? L(`Um só apoio: ${tx(c.apoios[fs[0].apoio]).toLowerCase()}.`, `A single anchor: ${tx(c.apoios[fs[0].apoio]).toLowerCase()}.`) : L(`${n} apoios diferentes.`, `${n} different anchors.`)}` : L('Sem nenhum fio.', 'No thread at all.'))); }));
    const semDinheiro = c.orcamento == null && !c.ameacas.some(a => a.perda) && !c.fios.some(f => f.custo), cx = semDinheiro ? null : h('dl', {}, c.orcamento != null ? linhaCaixa(L('Verba', 'Budget'), reais(c.orcamento)) : null, linhaCaixa(L('Gasto com proteção', 'Spent on protection'), reais(o.gasto), o.cabe ? '' : 'neg'), c.ameacas.some(a => a.perda) ? linhaCaixa(L('Perda que ficou descoberta', 'Loss left uncovered'), reais(o.exposta), 'total') : null);
    return [des, lista, cx];
  },
  anos(c, o) {
    const W = largura(), H = 280, n = o.anos.length, max = Math.max(c.topo || 0, o.maxima, o.reserva) * 1.06 || 1, y = v => 236 - v / max * 200, x = i => 80 + (i + .5) * (W - 100) / n;
    const des = quadro(W, H, L(`Custo de ${n} versões do mesmo ano. A pior custou ${reais(o.pior)}; ${o.calmos} foram calmas.`, `Cost of ${n} versions of the same year. The worst cost ${reais(o.pior)}; ${o.calmos} were calm.`),
      eixo(max, y, W),
      o.anos.map((a, i) => { const ruim = a.custo > o.reserva; return s('g', {}, [-2.6, 0, 2.6].map(d => s('path', { d: `M${x(i) + d} 236L${x(i) + d * .6} ${y(a.custo)}`, class: `q-fio fino ${ruim ? 'verm' : a.houve.length ? 'amar' : 'petr'}` })), alfinete(x(i), y(a.custo), ruim ? 'verm' : 'metal', ruim ? 6 : 3.6)); }),
      o.reserva ? s('path', { d: `M76 ${y(o.reserva)}H${W - 16}`, class: 'q-reserva' }) : null,
      s('text', { x: 78, y: 264, class: 'q-tx' }, L(`${n} versões do mesmo ano`, `${n} versions of the same year`)));
    const cx = h('dl', {}, linhaCaixa(L('Custo das proteções por ano', 'Protection cost per year'), reais(o.fixo)), linhaCaixa(L('Custo médio esperado por ano', 'Expected average cost per year'), reais(o.media)), linhaCaixa(L('Se tudo acontecer no mesmo ano', 'If it all happens in the same year'), reais(o.maxima), o.aguenta ? 'pos' : 'neg'), linhaCaixa(L('Versões em que o dinheiro não deu', 'Versions where the money ran out'), `${o.quebra} ${L('de', 'of')} ${n}`, `total${o.quebra ? ' neg' : ''}`));
    const nome = id => tx(c.riscos.find(r => r.id === id).nome);
    return [des, o.reserva ? h('ul', { class: 'gr-leg' }, h('li', {}, h('i', { class: 'lg-traco' }), L(`o que dá para pagar: ${reais(o.reserva)}`, `what you can pay: ${reais(o.reserva)}`))) : null, cx, tabela(L('Versões do ano', 'Versions of the year'), [L('Versão', 'Version'), L('O que houve', 'What happened'), L('Custo', 'Cost')], o.anos.map(a => [String(a.i), a.houve.map(nome).join(', ') || L('ano calmo', 'calm year'), reais(a.custo)]))];
  },
  reserva(c, o) {
    const W = largura(), H = 290, max = Math.max(o.reserva, ...o.linha.map(l => Math.max(l.saldo, l.renda, l.gasto))) * 1.08 || 1, y = v => 236 - v / max * 200, x = i => 94 + i * (W - 128) / 11, m = i => (getLang() === 'en' ? 'JFMAMJJASOND' : 'JFMAMJJASOND')[i];
    const des = quadro(W, H, L(`Doze meses. Menor saldo da reserva: ${reais(o.menor)}. ${o.faltou ? `Faltaram ${reais(o.faltou)}.` : 'Não faltou dinheiro.'}`, `Twelve months. Lowest reserve balance: ${reais(o.menor)}. ${o.faltou ? `${reais(o.faltou)} was missing.` : 'No money was missing.'}`),
      eixo(max, y, W),
      o.linha.map((l, i) => s('g', {}, [-3, 0, 3].map(d => s('path', { d: `M${x(i) + d} 236V${y(l.renda)}`, class: 'q-fio fino petr' })), s('path', { d: `M${x(i) - 11} ${y(l.gasto)}h22`, class: `q-gasto${l.imp ? ' imp' : ''}` }), s('text', { x: x(i), y: 256, class: 'q-num meio' }, m(i)))),
      s('path', { d: o.linha.map((l, i) => `${i ? 'L' : 'M'}${x(i)} ${y(l.saldo)}`).join(''), class: 'q-fio amar grosso' }), o.linha.map((l, i) => alfinete(x(i), y(l.saldo), l.saldo <= 0 ? 'verm' : 'amar', 6)));
    const leg = h('ul', { class: 'gr-leg' }, [['petr', L('renda do mês', 'month\'s income')], ['gasto', L('gasto do mês', 'month\'s spending')], ['amar', L('saldo da reserva', 'reserve balance')]].map(([k, r]) => h('li', {}, h('i', { class: `lg-${k}` }), r)));
    const cx = h('dl', {}, linhaCaixa(L('A reserva cobre', 'The reserve covers'), L(`${num(o.meses, 1)} meses de essencial`, `${num(o.meses, 1)} months of essentials`)), linhaCaixa(L('Menor saldo no ano', 'Lowest balance in the year'), reais(o.menor)), linhaCaixa(L('Dinheiro que faltou', 'Money that was missing'), reais(o.faltou), `total ${o.faltou > 0 ? 'neg' : 'pos'}`));
    return [des, leg, cx, tabela(L('Mês a mês', 'Month by month'), [L('Mês', 'Month'), L('Renda', 'Income'), L('Gasto', 'Spending'), L('Reserva', 'Reserve')], o.linha.map(l => [String(l.mes), reais(l.renda), reais(l.gasto) + (l.imp ? ' *' : ''), reais(l.saldo)]))];
  },
  apolice(c, o) {
    const W = largura(), max = Math.max(...o.casos.map(k => k.dano)), H = o.casos.length * 78 + 14, w = v => v / max * (W - 44);
    const des = quadro(W, H, L('Quanto a seguradora paga e quanto sobra para você em cada caso. A lista abaixo diz o mesmo.', 'How much the insurer pays and how much is left to you in each case. The list below says the same.'),
      o.casos.map((k, i) => { const y = 42 + i * 78, a = w(k.paga), b = w(k.voce), F = (x0, x1, cor) => x1 - x0 < 1 ? null : [-7, -3.5, 0, 3.5, 7].map((d, j) => s('path', { d: `M${x0} ${y + d}L${x1} ${y + (j % 2 ? -d : d)}`, class: `q-fio fino ${cor}` })); return s('g', {}, s('text', { x: 16, y: y - 16, class: 'q-tx' }, tx(k.nome)), F(20, 20 + a, 'petr'), F(20 + a, 20 + a + b, 'verm'), alfinete(20, y, 'metal', 5), alfinete(20 + a, y, 'amar', 5), alfinete(20 + a + b, y, 'metal', 5), s('text', { x: 16, y: y + 27, class: 'q-num' }, [a ? L(`seguradora ${reais(k.paga)}`, `insurer ${reais(k.paga)}`) : null, b ? L(`você ${reais(k.voce)}`, `you ${reais(k.voce)}`) : null].filter(Boolean).join('  ·  '))); }));
    const leg = h('ul', { class: 'gr-leg' }, h('li', {}, h('i', { class: 'lg-petr' }), L('a seguradora paga', 'the insurer pays')), h('li', {}, h('i', { class: 'lg-verm' }), L('você paga', 'you pay')));
    return [des, leg, h('ul', { class: 'tr-lista' }, o.casos.map(k => h('li', { class: k.cobre && k.paga > 0 ? 'ok' : 'nao' }, h('b', {}, tx(k.nome)), h('span', {}, k.cobre ? (k.paga > 0 ? L(`Coberto. Seguradora: ${reais(k.paga)}. Você: ${reais(k.voce)}.`, `Covered. Insurer: ${reais(k.paga)}. You: ${reais(k.voce)}.`) : L(`Coberto, mas o dano é menor que a franquia. Você: ${reais(k.voce)}.`, `Covered, but the damage is below the excess. You: ${reais(k.voce)}.`)) : L(`Fora da cobertura deste plano. Você: ${reais(k.voce)}.`, `Not covered by this plan. You: ${reais(k.voce)}.`))))),
      h('dl', {}, linhaCaixa(L('Prêmio por ano', 'Premium per year'), reais(o.premio)), linhaCaixa(L('Franquia', 'Excess'), reais(o.franquia)), linhaCaixa(L('Limite máximo', 'Maximum limit'), reais(o.limite)), linhaCaixa(L('Pior caso no seu bolso', 'Worst case from your pocket'), reais(o.piorBolso), `total ${o.piorBolso <= o.reserva ? 'pos' : 'neg'}`))];
  },
  caixa(c, o) {
    const W = largura(), H = 290, n = Math.max(12, o.linha.length), max = Math.max(...o.linha.map(l => l.caixa)) * 1.06, y = v => 236 - v / max * 200, x = i => 92 + i * (W - 116) / (n - 1 || 1), passo = Math.ceil(n / 13);
    const des = quadro(W, H, o.quebrou ? L(`O caixa paga ${o.dura} meses e acaba.`, `The cash pays for ${o.dura} months and runs out.`) : L(`O caixa ainda não acabou em ${o.dura} meses.`, `The cash has not run out in ${o.dura} months.`),
      eixo(max, y, W),
      o.linha.map((l, i) => s('g', {}, l.quebrou ? s('text', { x: x(i), y: 222, class: 'q-x' }, '✕') : [[-3, 0, 3].map(d => s('path', { d: `M${x(i) + d} 236V${y(l.caixa)}`, class: 'q-fio fino amar' })), alfinete(x(i), y(l.caixa), 'metal', 4.5)], i % passo ? null : s('text', { x: x(i), y: 256, class: 'q-num meio' }, String(l.mes)))),
      s('text', { x: 78, y: 278, class: 'q-tx' }, L('dinheiro em caixa, mês a mês', 'cash on hand, month by month')));
    const cx = h('dl', {}, linhaCaixa(L('Promessa em 12 meses, com juros sobre juros', 'Promise over 12 months, compounded'), `${num(o.ano, 0)}%`), linhaCaixa(L('Participantes no fim', 'Members at the end'), num(o.pessoas)), linhaCaixa(L('Meses pagos em dia', 'Months paid on time'), o.quebrou ? String(o.dura) : L(`${o.dura} ou mais`, `${o.dura} or more`), 'total'), linhaCaixa(L('Entradas que ainda devem voltar', 'Deposits still owed'), reais(o.devido)), linhaCaixa(L('O que há no caixa no fim', 'Cash left at the end'), reais(o.temCaixa), o.temCaixa < o.devido ? 'neg' : ''));
    return [des, cx, tabela(L('Caixa por mês', 'Cash by month'), [L('Mês', 'Month'), L('Participantes', 'Members'), L('Pago', 'Paid out'), L('Caixa', 'Cash')], o.linha.map(l => [String(l.mes), num(l.pessoas), l.quebrou ? L('não deu', 'fell short') : reais(l.pago), reais(l.caixa)]))];
  },
};

export function bancada(ex) {
  const c = ex.cenario, modelo = MODELOS[ex.modelo], id = `bn${++serie}`;
  let v = inicial(c), mexeu = false, travado = false; const entradas = {};
  const saida = h('div', { class: 'bn-saida' }), metas = h('ul', { class: 'bn-metas' }), vivo = h('p', { class: 'visualmente-oculto', role: 'status' });
  const calc = () => modelo(c, v);
  function campo(k) {
    const cid = `${id}-${k.id}`, nota = k.nota ? h('small', { id: `${cid}-n` }, tx(k.nota)) : null, desc = k.nota ? `${cid}-n` : null;
    if (k.tipo === 'liga') { const i = h('input', { type: 'checkbox', id: cid, 'aria-describedby': desc, onchange: () => muda(k, i.checked) }), f = c.fios?.findIndex(x => `f_${x.id}` === k.id) ?? -1; entradas[k.id] = x => { i.checked = !!x; }; return h('div', { class: `bn-liga${f >= 0 ? ` fio-${CORES[f % 6]}` : ''}` }, i, h('label', { for: cid }, tx(k.rot), nota)); }
    if (k.tipo === 'opc') {
      const rs = k.ops.map(([a], j) => h('input', { type: 'radio', name: cid, id: `${cid}-${j}`, class: 'visualmente-oculto', onchange: () => muda(k, a) })); entradas[k.id] = x => rs.forEach((r, j) => { r.checked = k.ops[j][0] === x; });
      return h('fieldset', { class: 'bn-placas' }, h('legend', {}, tx(k.rot), nota), h('span', { class: 'pl-ops' }, k.ops.map(([, b], j) => h('label', { for: `${cid}-${j}`, class: 'pl-op' }, rs[j], h('span', {}, tx(b))))));
    }
    const min = k.min ?? 0, max = k.max ?? 1e9, i = h('input', { type: 'text', inputmode: 'decimal', id: cid, autocomplete: 'off', 'aria-describedby': desc, onchange: () => { const x = parseFloat(i.value.replace(/\s/g, '').replace(/\.(?=\d{3}\b)/g, '').replace(',', '.')); por1(isFinite(x) ? x : v[k.id]); } });
    const mostra = x => num(x, 2), por1 = x => { const y = Math.min(max, Math.max(min, arred(x, 2))); i.value = mostra(y); muda(k, y); }, passo = d => () => { if (!travado) por1(v[k.id] + d * k.passo); };
    entradas[k.id] = x => { i.value = mostra(x); };
    return h('div', { class: 'bn-campo' }, h('label', { for: cid }, tx(k.rot), nota), h('span', { class: 'bn-num' }, h('button', { type: 'button', class: 'bn-mm', 'aria-label': `${L('Menos', 'Less')}: ${tx(k.rot)}`, onclick: passo(-1) }, '−'), h('span', { class: 'bn-caixa' }, k.tipo === 'dinheiro' ? h('span', { class: 'bn-un' }, 'R$') : null, i, k.un ? h('span', { class: 'bn-un' }, tx(k.un)) : null), h('button', { type: 'button', class: 'bn-mm', 'aria-label': `${L('Mais', 'More')}: ${tx(k.rot)}`, onclick: passo(1) }, '+')));
  }
  function muda(k, x) { v[k.id] = x; mexeu = true; pinta(); }
  function pinta() {
    const o = calc(), abertos = [...saida.querySelectorAll('details')].map(d => d.open);
    saida.replaceChildren(...VISTAS[ex.modelo](c, o).flat().filter(Boolean)); saida.querySelectorAll('details').forEach((d, i) => { d.open = !!abertos[i]; });
    let n = 0; metas.replaceChildren(...ex.metas.map(m => { const ok = cumpre(m.c, o); if (ok) n++; return h('li', { class: ok ? 'ok' : '' }, h('span', { class: 'mt-m', 'aria-hidden': 'true' }), h('span', {}, rico(m.t, 'span'), h('span', { class: 'visualmente-oculto' }, ok ? L(' (feito)', ' (done)') : L(' (falta)', ' (to do)')))); }));
    if (mexeu) vivo.textContent = L(`${n} de ${ex.metas.length} metas prontas`, `${n} of ${ex.metas.length} goals done`);
  }
  // na trama a coluna dos fios é longa: as metas ficam ao lado do quadro
  const naTrama = ex.modelo === 'trama', fazer = h('div', { class: 'bn-fazer' }, h('p', { class: 'bn-tit' }, L('O que fazer', 'What to do')), metas);
  const el = h('div', { class: `bancada modelo-${ex.modelo}` }, h('div', { class: 'bn-papel' }, h('p', { class: 'bn-tit' }, tx(c.titulo)), c.nota ? rico(c.nota, 'p', { class: 'bn-nota' }) : null, h('div', { class: 'bn-campos' }, c.campos.map(campo)), naTrama ? null : fazer), h('div', { class: 'bn-lado' }, saida, naTrama ? fazer : null, vivo));
  const por = nv => { v = { ...nv }; for (const [k, p] of Object.entries(entradas)) p(v[k]); };
  const resolver = z => { mexeu = true; por({ ...v, ...z }); pinta(); el.dispatchEvent(new Event('change', { bubbles: true })); };
  el.resolver = resolver; por(v); pinta();
  return {
    el, focar: () => el.querySelector('input'), resolver,
    recomecar: h('button', { type: 'button', class: 'btn cru', onclick: () => { if (travado) return; mexeu = false; por(inicial(c)); pinta(); } }, L('Recomeçar', 'Start over')),
    conferir() {
      if (!mexeu) return { vazio: t('treineAntes') };
      const o = calc(), falta = ex.metas.filter(m => !cumpre(m.c, o)); if (!falta.length) return { ok: true, detalhe: 'bancada' };
      return { ok: false, quase: falta.length === 1, porque: falta[0].erro, msg: L(`Falta: ${falta.map(m => tx(m.t).replace(/\*/g, '')).join('; ')}.`, `Still to do: ${falta.map(m => tx(m.t).replace(/\*/g, '')).join('; ')}.`), detalhe: `metas ${falta.length}` };
    },
    valores: () => ({ ...v }), saida: calc,
    travar() { travado = true; el.querySelectorAll('.bn-campos input,.bn-campos .bn-mm').forEach(x => { x.disabled = true; }); },
  };
}
