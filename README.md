![Hedgehog, o ouriço feito de fios, com Dona Zilá e Nico na vila pregada num quadro de madeira](img/og.jpg)

# Hedgehog.risk

**Enxergue. Meça. Proteja.** · *Spot it. Size it. Shield it.*

Jogo gratuito de **gestão de riscos, seguros e golpes** para o dia a dia, com Hedgehog, um ouriço feito de fios que se enrola, confere e só depois age. Faz parte da [Code Fauna](https://yucavalcante.com/code-fauna/).

[Jogar](https://yucavalcante.com/hedgehog-risk/) · [Ementa](https://yucavalcante.com/hedgehog-risk/ementa/) · [Aulas para ler](https://yucavalcante.com/hedgehog-risk/aulas/) · [In English](#in-english)

## O que tem

- **10 mundos, 30 missões e um projeto final com três casos**: mapa de riscos, perda média e pior caso, os quatro tratamentos (evitar, reduzir, transferir, aceitar), reserva de emergência, apólice e franquia, golpes por pressão, pirâmide financeira, contestação do Pix pelo MED, cópia de segurança e plano de continuidade.
- **Cinco bancadas**: a trama de fios, os vinte anos possíveis, o ano da reserva, a comparação de apólices e o caixa do clube.
- **Conversas simuladas**, sempre do lado de quem se defende. Parar e conferir está disponível em todos os passos.
- **Plano de bolso**: telefones, palavra da família e primeiras ações para imprimir. Fica só no aparelho.
- Português e inglês, celular e computador, teclado e leitor de tela, sem instalar nada. Certificado gratuito de 14 horas.

> O jogo não substitui advogado, corretor de seguros, Procon nem o seu banco. Prazos, leis e canais têm fonte e data de conferência em `js/jogo/parametros.js` e na tela "Regras e fontes". O conteúdo ainda não foi revisado por um especialista humano em seguros ou defesa do consumidor.

## Como rodar

```sh
python3 -m http.server 8765
# abra http://localhost:8765/
```

## Como é feito

HTML, CSS e JavaScript puros, sem etapa de build. O conteúdo é escrito em Python e vira JSON e páginas.

| Pasta | O que tem |
| --- | --- |
| `ferramentas/ato1.py` a `ato3.py`, `projeto_final.py` | missões e projeto, em PT e EN |
| `ferramentas/gerar_conteudo.py` | gera `conteudo/jogo.json` |
| `ferramentas/gerar_paginas.py` | gera `index.html`, `ementa/`, `aulas/` e `404.html` |
| `ferramentas/arte/` | a arte de fio e alfinete, desenhada por código |
| `js/jogo/contas.js` | os modelos das bancadas, em funções puras |
| `js/jogo/parametros.js` | prazos, leis, canais, fontes e data de conferência |
| `supabase/esquema.sql` | tabela do progresso para quem usa a conta opcional |

## Testes

```sh
python3 ferramentas/gerar_conteudo.py --conferir
python3 ferramentas/gerar_paginas.py --conferir
python3 ferramentas/conferir_respostas.py
node testes/contas.mjs    # os números do GDD e as bancadas
node testes/textos.mjs
npm install --no-save playwright axe-core
node testes/jogo.mjs http://localhost:8765/
node testes/conta.mjs http://localhost:8765/
node testes/acessibilidade.mjs http://localhost:8765/
```

## In English

**Hedgehog.risk** is a free game about **everyday risk, insurance and scams**, with a hedgehog made of thread who curls up, checks and only then acts. Ten worlds, 30 missions and a final project go from mapping risks to weaving a protection plan someone else can follow, with Brazilian rules and their sources. Scams are always seen from the defender's side. Play at <https://yucavalcante.com/hedgehog-risk/?lang=en>.

## Licença

Código sob [AGPL-3.0](LICENSE). Textos e imagens sob [CC BY-NC-SA 4.0](LICENSE-CONTEUDO). Criado por [Yury Cavalcante](https://yucavalcante.com/).
