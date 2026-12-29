// Hedgehog.risk: o Hedgehog vivo. Quatro poses de fio e alfinete (normal, feliz, preocupa e bola) que o CSS troca.
// No erro ele faz o que todo ouriço faz: se enrola. E logo espia, para mostrar que dá para tentar de novo.
import { h, bicho, nomeQuem } from './ui.js';

export function ouricoVivo(classe = '') {
  const el = h('div', { class: `ourico ${classe}`, 'aria-hidden': 'true' }, [['normal', 'hedgehog', 900, 700], ['feliz', 'hedgehog-feliz', 900, 700], ['preocupa', 'hedgehog-preocupa', 900, 700], ['bola', 'hedgehog-bola', 700, 640]].map(([k, a, w, x]) => h('img', { class: `ov-${k}`, src: `img/${a}.webp`, alt: '', width: w, height: x })));
  let tempo = null;
  return { el, reagir(tipo) {
    clearTimeout(tempo); el.classList.remove('feliz', 'preocupa', 'bola');
    if (tipo === 'preocupa') { el.classList.add('bola'); tempo = setTimeout(() => { el.classList.remove('bola'); el.classList.add('preocupa'); }, 1500); }
    else if (tipo) el.classList.add(tipo);
  } };
}
// O guia das telas focadas: retrato (celular) ou corpo inteiro (computador) com o balão. dizer(texto) troca a fala.
export function guia(limpar, rico) {
  const vivo = ouricoVivo('no-palco'), balao = h('div', { class: 'balao', role: 'status' });
  const ret = h('span', { class: 'guia-ret', 'aria-hidden': 'true' }, ['', '-feliz', '-bola'].map(s => h('img', { class: `gr${s || '-normal'}`, src: `img/retrato-hedgehog${s}.webp`, alt: '', width: 200, height: 200 })));
  const el = h('div', { class: 'guia' }, h('div', { class: 'guia-fala' }, ret, balao), vivo.el);
  return { el, balao, dizer(txt) { limpar(balao).append(rico(txt)); }, reagir(x) { vivo.reagir(x); el.dataset.humor = x || ''; } };
}
export { bicho, nomeQuem };
