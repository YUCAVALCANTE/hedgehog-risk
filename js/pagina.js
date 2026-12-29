// Hedgehog.risk: idioma das páginas de leitura (ementa, aulas e 404) e a simulação de mexer da ementa.
import { idiomaInicial, setLang, getLang, L } from './jogo/i18n.js';
import { s } from './jogo/ui.js';
import { reais, num } from './jogo/bancada.js';
const SELIC = 13.75; // % ao ano, dezembro de 2026 (fonte em jogo/parametros.js)
const prova = document.querySelector('[data-prova]');
function pintarProva() {
  if (!prova) return;
  const campo = prova.querySelector('input'), i = +campo.value / 100, cresce = Array.from({ length: 13 }, (_, m) => 1000 * (1 + i) ** m), base = Array.from({ length: 13 }, (_, m) => 1000 * (1 + SELIC / 100) ** (m / 12)), topo = Math.max(cresce[12], 3200) * 1.06;
  const X = m => 44 + m * 37.5, Y = v => 262 - 226 * (v / topo), anual = (cresce[12] / 1000 - 1) * 100;
  document.querySelector('[data-taxa]').textContent = `${campo.value}%`; campo.setAttribute('aria-valuetext', L(`${campo.value}% ao mês`, `${campo.value}% a month`));
  const linha = (v, c) => s('path', { d: v.map((x, m) => `${m ? 'L' : 'M'}${X(m)} ${Y(x).toFixed(1)}`).join(''), class: `q-fio ${c}` });
  document.querySelector('[data-fios]').replaceChildren(s('svg', { viewBox: '0 0 540 306', role: 'img', 'aria-label': L(`Mil reais viram ${reais(Math.round(cresce[12]))} em 12 meses com a promessa e ${reais(Math.round(base[12]))} com a Selic.`, `One thousand reais become ${reais(Math.round(cresce[12]))} in 12 months with the promise and ${reais(Math.round(base[12]))} with the Selic rate.`) },
    cresce.map((v, m) => s('path', { d: `M${X(m)} 262L${X(m)} ${Y(v).toFixed(1)}`, class: 'q-fio fino cru' })), s('path', { d: `M${X(0)} 262H${X(12)}`, class: 'q-fio cru' }), linha(cresce, 'verm grosso'), linha(base, 'amar grosso'),
    cresce.map((v, m) => [s('circle', { cx: X(m) + 2, cy: Y(v) + 4, r: 5, fill: '#0f0804', opacity: .5 }), s('circle', { cx: X(m), cy: Y(v), r: 5, fill: '#d9d3c7' }), s('circle', { cx: X(m) - 1.4, cy: Y(v) - 1.6, r: 1.8, fill: '#fff' })]),
    s('text', { x: X(0), y: 290 }, L('hoje', 'today')), s('text', { x: X(12), y: 290, 'text-anchor': 'end' }, L('12 meses', '12 months'))));
  document.querySelector('[data-frase]').textContent = L(`${campo.value}% ao mês são ${num(anual)}% ao ano: ${reais(1000)} teriam de virar ${reais(Math.round(cresce[12]))}. Com a Selic, ${reais(Math.round(base[12]))}. `, `${campo.value}% a month is ${num(anual)}% a year: ${reais(1000)} would have to become ${reais(Math.round(cresce[12]))}. With the base rate, ${reais(Math.round(base[12]))}. `) + (i >= .03 ? L('Pergunte de onde vem a diferença.', 'Ask where the difference comes from.') : L('Mesmo aqui, pergunte qual é o risco.', 'Even here, ask what the risk is.'));
}
const TITULO = document.title;
function pintar() {
  const l = getLang(); document.documentElement.lang = l === 'en' ? 'en' : 'pt-BR';
  document.querySelectorAll('[data-l]').forEach(el => { el.hidden = el.dataset.l !== l; });
  document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === l)));
  // em português fica o título completo da página (é o que a busca mostra); em inglês, o do topo da página
  const h = document.querySelector('h1'); document.title = l === 'pt' || !h ? TITULO : `${[...h.querySelectorAll(`[data-l=${l}]`)].map(x => x.textContent).join(' ')} · Hedgehog.risk`;
  pintarProva();
}
setLang(idiomaInicial());
document.querySelectorAll('[data-lang]').forEach(b => b.addEventListener('click', () => { setLang(b.dataset.lang, true); pintar(); }));
prova?.querySelector('input').addEventListener('input', pintarProva);
pintar();
