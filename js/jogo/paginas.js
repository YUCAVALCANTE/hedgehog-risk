// Hedgehog.risk: telas de leitura (o ouriço de verdade; regras e fontes; glossário) e o plano de bolso, que a pessoa preenche e imprime.
// O que se escreve no plano fica só neste aparelho: não vai para a conta, nem para as métricas (só a quantidade de campos preenchidos).
import { t, tx, L, getLang, nomeMundo } from './i18n.js';
import { h, limpar, rico, rodape } from './ui.js';
import * as E from './estado.js';
import { REGRAS, PREMISSAS, CONFERIDO } from './parametros.js';
import { reais } from './bancada.js';

const dataCurta = d => new Intl.DateTimeFormat(getLang() === 'en' ? 'en-GB' : 'pt-BR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(d));
const voltar = () => h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante'));
const fonte = ([n, u]) => h('p', { class: 'fonte' }, L('Fonte: ', 'Source: '), h('a', { href: u, rel: 'noopener' }, n));

export function telaRegras(raiz) {
  limpar(raiz).append(h('div', { class: 'pagina' }, voltar(), h('article', { class: 'papel' }, h('h1', { tabindex: '-1' }, t('regras')),
    h('p', { class: 'lead' }, L('Prazo, lei e canal mudam. Aqui está o que valia no dia da conferência, com a fonte de cada ponto. A versão em inglês também usa as regras do Brasil.', 'Deadlines, laws and channels change. Here is what applied on the day we checked, with the source for each point. The English version uses Brazilian rules too.')),
    h('p', { class: 'lembrete' }, h('b', {}, L('Conferido em ', 'Checked on '), dataCurta(CONFERIDO), '. '), L('Diante de um problema de verdade, confirme no canal oficial. Este jogo não substitui advogado, Procon nem o seu banco.', 'Facing a real problem, confirm through the official channel. This game does not replace a lawyer, a consumer agency or your bank.')),
    REGRAS.map(g => h('section', {}, h('h2', { class: 'sep' }, tx(g.g)), g.itens.map(x => h('section', { class: 'verbete' }, h('h3', {}, tx(x.t)), rico(x.d), fonte(x.f))))),
    h('h2', { class: 'sep' }, L('Premissas do jogo', 'The game\'s assumptions')), h('p', {}, L('Estes pontos são escolhas nossas para ensinar, não dados oficiais:', 'These points are our choices for teaching, not official data:')), h('ul', { class: 'lista-leis' }, PREMISSAS.map(x => h('li', {}, tx(x))))), rodape()));
  raiz.querySelector('h1').focus();
}

export function telaOurico(raiz) {
  const V = [
    [L('Uma bola com cordão', 'A drawstring ball'), L('O ouriço-europeu tem de 5 a 7 mil espinhos e mede de 20 a 30 cm. Um músculo em volta do corpo fecha como o cordão de um saco: puxou, virou bola. É o que o Hedgehog faz quando se assusta.', 'The European hedgehog has 5,000 to 7,000 spines and measures 20 to 30 cm. A muscle around its body closes like the cord of a drawstring bag: one pull and it is a ball. That is what Hedgehog does when startled.')],
    [L('Fechar não é fugir', 'Curling up is not running away'), L('Enrolado, ele protege a barriga e o rosto e espera o perigo passar. Depois abre e segue. No jogo é igual: parar, conferir e só então andar.', 'Curled up, it protects its belly and face and waits for danger to pass. Then it opens and moves on. The game works the same way: stop, check and only then move.')],
    [L('No Brasil, “ouriço” costuma ser outro bicho', 'In Brazil, “ouriço” is usually another animal'), L('O ouriço-cacheiro é um roedor, da família Erethizontidae. Vive em árvores, é noturno e se segura pela cauda. Parece parente do Hedgehog, mas não é.', 'The Brazilian porcupine, or *ouriço-cacheiro*, is a rodent in the family Erethizontidae. It lives in trees, is nocturnal and holds on with its tail. It looks like Hedgehog\'s relative, but it is not.')],
    [L('Achou um?', 'Found one?'), L('Observe de longe. Não toque, não persiga e não tente criar em casa. Se estiver ferido, chame o órgão ambiental da sua cidade.', 'Watch from a distance. Do not touch it, chase it or try to keep it as a pet. If it is hurt, call your local wildlife authority.')]];
  limpar(raiz).append(h('div', { class: 'pagina' }, voltar(), h('article', { class: 'papel' }, h('p', { class: 'kicker' }, 'Erinaceus europaeus'), h('h1', { tabindex: '-1' }, t('ourico')),
    h('div', { class: 'duas-especies' }, h('img', { src: 'img/hedgehog.webp', alt: L('Hedgehog em pé, feito de fios', 'Hedgehog standing, made of thread'), width: 900, height: 700 }), h('img', { src: 'img/hedgehog-bola.webp', alt: L('Hedgehog enrolado em bola', 'Hedgehog curled into a ball'), width: 700, height: 640 })),
    V.map(([a, b]) => h('section', { class: 'verbete' }, h('h2', {}, a), rico(b))),
    fonte(['Hedgehog Street', 'https://www.hedgehogstreet.org/about-hedgehogs/hedgehog-biology/']), fonte(['InfoEscola, porco-espinho', 'https://www.infoescola.com/animais/porco-espinho/']), h('p', { class: 'fonte' }, L('Conferido em ', 'Checked on '), dataCurta(CONFERIDO), '.')), rodape()));
  raiz.querySelector('h1').focus();
}

export function telaGlossario(C, raiz) {
  const vistos = new Map();
  for (const m of C.mundos) for (const id of m.missoes) for (const x of C.missoes[id].termos) { const k = tx(x.t).toLowerCase(); if (!vistos.has(k)) vistos.set(k, { t: tx(x.t), d: x.d, m: m.numero }); }
  const lista = [...vistos.values()].sort((a, b) => a.t.localeCompare(b.t, getLang() === 'en' ? 'en' : 'pt-BR'));
  const dl = h('dl', { class: 'glossario' }), conta = h('p', { class: 'small', role: 'status' }), campo = h('input', { id: 'gl-busca', type: 'search', autocomplete: 'off', oninput: () => pintar() });
  const limpo = x => x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  function pintar() {
    const q = limpo(campo.value.trim()), r = lista.filter(x => !q || limpo(`${x.t} ${tx(x.d)}`).includes(q));
    dl.replaceChildren(...r.map(x => h('div', {}, h('dt', {}, x.t, h('small', {}, `${String(x.m).padStart(2, '0')} ${nomeMundo(x.m)}`)), h('dd', {}, rico(x.d, 'span')))));
    conta.textContent = L(`${r.length} ${r.length === 1 ? 'palavra' : 'palavras'}`, `${r.length} ${r.length === 1 ? 'word' : 'words'}`);
  }
  limpar(raiz).append(h('div', { class: 'pagina' }, voltar(), h('article', { class: 'papel' }, h('h1', { tabindex: '-1' }, t('glossario')), h('p', { class: 'gl-busca' }, h('label', { for: 'gl-busca' }, L('Procurar', 'Search')), campo), conta, dl), rodape()));
  pintar(); raiz.querySelector('h1').focus();
}

// ---------- plano de bolso ----------
const CHAVE = 'hedgehog-risk:bolso';
const ler = () => { try { const j = JSON.parse(localStorage.getItem(CHAVE)); if (j && typeof j === 'object' && !Array.isArray(j)) return j; } catch { /* sem armazenamento */ } return {}; };
// [id, rótulo, ajuda]
const PARTES = () => [
  [L('Se alguém pedir dinheiro com pressa', 'If someone asks for money in a hurry'), [
    ['conf', L('Quem eu chamo antes de pagar', 'Who I call before paying'), L('Uma pessoa calma, que atende.', 'Someone calm who picks up.')],
    ['palavra', L('Onde combinamos a palavra da família', 'Where we agreed our family word'), L('Não escreva a palavra aqui: só com quem ela foi combinada.', 'Do not write the word here: only who you agreed it with.')],
    ['banco', L('Onde está o telefone oficial do banco', 'Where the bank\'s official number is'), L('Por exemplo: atrás do cartão.', 'For example: on the back of the card.')]]],
  [L('Se o dinheiro já saiu ou o celular sumiu', 'If the money is gone or the phone is missing'), [
    ['bloqueio', L('De que aparelho eu bloqueio as contas', 'Which device I use to block accounts'), L('Pense no dia em que o seu celular não está com você.', 'Think of a day when you do not have your phone.')],
    ['alerta', L('Quem pode emitir o alerta por mim', 'Who can raise the alert for me'), L('A pessoa cadastrada no Celular Seguro ou na sua operadora.', 'The person registered with your phone service.')]]],
  [L('Se a casa for atingida', 'If the home is hit'), [
    ['encontro', L('Onde nos encontramos', 'Where we meet'), L('Um lugar alto e conhecido por todos.', 'A high place everyone knows.')],
    ['docs', L('Onde estão os documentos e a cópia', 'Where the documents and the copy are'), L('A cópia fica em outro endereço ou na nuvem.', 'The copy lives at another address or in the cloud.')],
    ['seguro', L('Seguradora e número da apólice', 'Insurer and policy number'), L('E o canal para avisar o sinistro.', 'And the channel for reporting a claim.')],
    ['ajuda', L('Quem precisa de ajuda para sair', 'Who needs help to get out'), L('Criança, pessoa idosa, bicho, remédio de uso contínuo.', 'Children, older people, pets, regular medicine.')]]]];

const figura = n => h('img', { class: 'bolso-fig', src: `img/mundo-${String(n).padStart(2, '0')}.webp`, alt: '', width: 560, height: 509 });

export function telaBolso(raiz) {
  const K = ler(), folha = h('section', { class: 'papel folha-plano bolso-folha', 'aria-label': L('O seu plano, pronto para imprimir', 'Your plan, ready to print') }), partes = PARTES(), ids = partes.flatMap(p => p[1].map(c => c[0]));
  const nReais = x => { const v = Number(String(x || '').replace(/\D/g, '')); return Number.isFinite(v) ? Math.min(v, 9999999) : 0; };
  const guardar = () => { try { localStorage.setItem(CHAVE, JSON.stringify(K)); } catch { /* sem armazenamento */ } const n = ids.filter(i => K[i]?.trim()).length + (nReais(K.gasto) ? 1 : 0); if (n !== (E.estado().ajustes.bolso || 0)) E.ajustar('bolso', n); };
  function pintar() {
    const g = nReais(K.gasto), m = Number(K.meses) || 3, vazio = () => h('span', { class: 'bolso-vazio' }, '');
    folha.replaceChildren(h('p', { class: 'ft-tit' }, t('bolso')), h('p', { class: 'bolso-freio' }, L('Pare. Confira por outro caminho. Só depois aja.', 'Stop. Check another way. Only then act.')),
      ...partes.map(([tit, cs]) => h('section', {}, h('h2', {}, tit), h('dl', {}, cs.map(([id, rot]) => h('div', {}, h('dt', {}, rot), h('dd', {}, K[id]?.trim() || vazio())))))),
      h('section', {}, h('h2', {}, L('Minha reserva', 'My reserve')), h('p', {}, g ? L(`${reais(g)} por mês × ${m} meses = ${reais(g * m)}`, `${reais(g)} a month × ${m} months = ${reais(g * m)}`) : L('Escreva o essencial do mês para ver a meta.', 'Enter your monthly essentials to see the target.'))));
  }
  const campo = ([id, rot, ajuda]) => { const i = h('input', { id: `b-${id}`, type: 'text', maxlength: '90', autocomplete: 'off', 'aria-describedby': `b-${id}-a`, value: K[id] || '', oninput: () => { K[id] = i.value; guardar(); pintar(); } }); return h('div', { class: 'bolso-campo' }, h('label', { for: `b-${id}` }, rot), h('small', { id: `b-${id}-a` }, ajuda), i); };
  const gasto = h('input', { id: 'b-gasto', type: 'text', inputmode: 'numeric', maxlength: '9', autocomplete: 'off', value: K.gasto || '', oninput: () => { K.gasto = gasto.value; guardar(); pintar(); } });
  const meses = h('select', { id: 'b-meses', onchange: () => { K.meses = meses.value; guardar(); pintar(); } }, [1, 2, 3, 4, 6, 9, 12].map(n => h('option', { value: n, selected: n === (Number(K.meses) || 3) }, L(`${n} ${n === 1 ? 'mês' : 'meses'}`, `${n} month${n === 1 ? '' : 's'}`))));
  limpar(raiz).append(h('div', { class: 'pagina' }, voltar(), h('article', { class: 'papel bolso-form' }, h('h1', { tabindex: '-1' }, t('bolso')), h('p', { class: 'lead' }, L('Na hora do susto ninguém pensa bem. Decida agora, com calma, e deixe impresso perto do telefone.', 'Nobody thinks well in a scare. Decide now, calmly, and keep a printed copy near the phone.')),
    h('p', { class: 'lembrete' }, L('**Nunca escreva senha, código ou número de cartão aqui.** Tudo fica só neste aparelho.', '**Never write a password, code or card number here.** Everything stays on this device.').split('**').map((x, i) => (i % 2 ? h('b', {}, x) : x))),
    partes.map(([tit, cs], k) => h('fieldset', { class: 'bolso-parte' }, h('legend', {}, tit), figura([6, 8, 9][k]), cs.map(campo))),
    h('fieldset', { class: 'bolso-parte' }, h('legend', {}, L('Minha reserva', 'My reserve')), figura(4), h('div', { class: 'bolso-campo' }, h('label', { for: 'b-gasto' }, L('Gasto essencial do mês', 'Essential spending per month')), h('span', { class: 'bn-caixa' }, h('span', { 'aria-hidden': 'true' }, 'R$'), gasto)), h('div', { class: 'bolso-campo' }, h('label', { for: 'b-meses' }, L('Meses de proteção', 'Months of protection')), meses))),
  folha, h('p', { class: 'acoes' }, h('button', { type: 'button', class: 'btn vermelho', onclick: () => print() }, L('Imprimir', 'Print')), h('button', { type: 'button', class: 'btn cru', onclick: () => { for (const k of Object.keys(K)) delete K[k]; try { localStorage.removeItem(CHAVE); } catch { /* sem armazenamento */ } guardar(); telaBolso(raiz); } }, L('Apagar tudo', 'Clear everything')))), rodape());
  pintar(); raiz.querySelector('h1').focus();
}
