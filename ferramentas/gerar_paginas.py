"""Gera as páginas do Hedgehog.risk a partir do conteúdo: index.html (a casca do jogo), ementa/, aulas/ e 404.html.
As páginas estáticas trazem português e inglês (data-l); js/pagina.js mostra o idioma escolhido. Sem JavaScript, fica o português.
Uso: python3 ferramentas/gerar_paginas.py [--conferir]"""
import html, json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo/jogo.json").read_text(encoding="utf-8"))
S = json.loads((RAIZ / "conteudo/site.json").read_text(encoding="utf-8"))["mundos"]
V = 1  # versão do CSS: suba ao mudar css/
URL = "https://yucavalcante.com/hedgehog-risk/"
HORAS = 14
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://mssudkzjvzbbdnlwnxso.supabase.co https://*.goatcounter.com; object-src 'none'; base-uri 'self'; form-action 'none'")
e = lambda s: html.escape(str(s), quote=False)
def neg(s): return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", re.sub(r"(\d) (?=(?:h|min|mil|reais|anos|dias|meses|%)(?!\w))", "\\1\u00a0", e(s))).replace("R$ ", "R$\u00a0")
def rico(s):
    sai, lista = [], []
    for l in s.split("\n") + [""]:
        if l.startswith("- "): lista.append(f"<li>{neg(l[2:])}</li>"); continue
        if lista: sai.append("<ul>" + "".join(lista) + "</ul>"); lista = []
        if l.strip(): sai.append(f"<p>{neg(l)}</p>")
    return "".join(sai)
def duas(tag, pt, en, cls="", f=neg):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-l="pt">{f(pt)}</{tag}><{tag}{c} data-l="en" lang="en" hidden>{f(en)}</{tag}>'
def d(tag, o, cls="", f=neg):
    if isinstance(o, str): return f"<{tag}>{f(o)}</{tag}>"
    return duas(tag, o["pt"], o["en"], cls, f)
vai = lambda pt, en: f'<span data-l="pt">{neg(pt)}</span><span data-l="en" lang="en" hidden>{neg(en)}</span>'
QUEM = {"hedgehog": ("Hedgehog", "Hedgehog"), "zila": ("Dona Zilá", "Dona Zilá"), "nico": ("Nico", "Nico")}
ATO = [("Alfinete", "Pin", "Enxergar o risco e medir o tamanho dele.", "See the risk and size it up."), ("Linha", "Thread", "Guardar, contratar e não morder a isca.", "Save, insure and refuse the bait."), ("Nó", "Knot", "Agir nas primeiras horas, recuperar e ensaiar.", "Act in the first hours, recover and rehearse.")]
img = lambda r, nome, w, h, cls="", extra=' loading="lazy"': f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}img/{nome}" alt="" width="{w}" height="{h}"{extra}>'
PROV = {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"}

def cabeca(r, cam, titulo, desc, ld, tipo="website", jogo=False):
    assert len(titulo) <= 60 and len(desc) <= 155, (titulo, len(titulo), len(desc))
    u = URL + cam
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{e(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#37241a">
<link rel="canonical" href="{u}">
<link rel="icon" href="{r}img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<link rel="manifest" href="{r}manifest.webmanifest">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preload" href="{r}fontes/zilla-slab-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/base.css?v={V}">
<link rel="stylesheet" href="{r}css/{"jogo" if jogo else "paginas"}.css?v={V}">
{"".join(f'<link rel="preload" href="img/{i}.webp" as="image">' for i in ("btn-vermelho", "logo")) if jogo else ""}{f'<link rel="modulepreload" href="{r}js/jogo/app.js">' if jogo else f'<script src="{r}js/pagina.js" type="module"></script>'}
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
'''
def topo(r):
    return f'''<body>
<a class="pular" href="#conteudo">{vai("Pular para o conteúdo", "Skip to content")}</a>
<header class="topo"><div class="topo-in">
  <a class="voltar-cf" href="/code-fauna/" aria-label="Code Fauna"><span aria-hidden="true">‹</span><span class="vt">Code Fauna</span></a>
  <a class="marca" href="{r}">Hedgehog.risk</a>
  <div class="lang" role="group" aria-label="Idioma / Language"><button type="button" data-lang="pt" aria-pressed="true" aria-label="PT, português">PT</button><button type="button" data-lang="en" aria-pressed="false" aria-label="EN, English">EN</button></div>
</div></header>
<main id="conteudo" tabindex="-1">
'''
def pe(r):
    return f'''</main>
<footer class="rodape">
  <p>{vai("Hedgehog.risk faz parte da Code Fauna: jogos educacionais gratuitos e de código aberto, por Yury Cavalcante.", "Hedgehog.risk is part of Code Fauna: free, open source educational games by Yury Cavalcante.")}</p>
  <p class="links"><a href="{r}">{vai("Jogar", "Play")}</a><a href="{r}ementa/">{vai("Ementa", "Syllabus")}</a><a href="{r}aulas/">{vai("Aulas para ler", "Lessons to read")}</a><a href="/code-fauna/">{vai("Todos os jogos", "All games")}</a><a href="https://github.com/YUCAVALCANTE/hedgehog-risk">GitHub</a><a href="/code-fauna/privacidade/">{vai("Privacidade", "Privacy")}</a><a href="/code-fauna/termos/">{vai("Termos", "Terms")}</a></p>
</footer>
</body>
</html>
'''
def curso(u):
    return {"@context": "https://schema.org", "@type": "Course", "name": "Hedgehog.risk · Curso grátis de riscos, seguros e golpes", "url": u, "image": URL + "img/og.jpg",
      "description": "Gestão de riscos, seguros e golpes para o dia a dia, jogando: mapa de riscos, perda média, reserva de emergência, franquia e apólice, falsa central, pirâmide financeira, contestação do Pix pelo MED, backup e plano de continuidade.",
      "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "educationalLevel": "Iniciante",
      "teaches": ["gestão de riscos", "perda média e pior perda", "reserva de emergência", "seguro, franquia e apólice", "golpe do Pix e MED", "engenharia social", "pirâmide financeira", "backup e plano de continuidade"],
      "provider": PROV, "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
      "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": f"PT{HORAS}H"},
      "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
      "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']} · {S[m['numero'] - 1]['nome_pt']}", "description": m["tema"]["pt"]} for m in C["mundos"]]}

saida = {}
# ---------- o jogo
lista = "\n".join(f'      <li><a href="aulas/{m["numero"]:02d}/">{e(S[m["numero"] - 1]["nome_pt"])}: {e(m["tema"]["pt"])}</a> ' + "; ".join(e(C["missoes"][i]["titulo"]["pt"]) for i in m["missoes"]) + "</li>" for m in C["mundos"])
saida["index.html"] = cabeca("", "", "Curso grátis de riscos, seguros e golpes · Hedgehog.risk", "Aprenda a medir riscos, ler apólice, montar reserva e escapar do golpe do Pix jogando com o ouriço Hedgehog. 10 mundos, em português e inglês. Grátis.", curso(URL), jogo=True) + f'''<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="carregando">
    <h1>Hedgehog.risk: curso grátis de riscos, seguros e golpes</h1>
    <p>Um telhado voa, uma mensagem promete dinheiro fácil e alguém liga dizendo ser do banco. Com o Hedgehog, um ouriço feito de fios, você aprende a medir o que pode dar errado, montar uma reserva, ler uma apólice, reconhecer golpes e agir nas primeiras horas. São {len(C["mundos"])} mundos, {len(C["ordem"])} missões, um projeto final e certificado gratuito, em português e inglês, sem instalar nada.</p>
    <p>Esticando os fios…</p>
    <ol>
{lista}
    </ol>
    <p><a href="ementa/">Ver a ementa completa</a></p>
  </div>
</main>
<noscript><p class="carregando">O jogo precisa de JavaScript. As <a href="aulas/">aulas para ler</a> funcionam sem ele.</p></noscript>
<script type="module" src="js/jogo/app.js"></script>
</body>
</html>
'''
# ---------- a ementa: um quadro só, com uma linha vermelha que desce de figura em figura; o texto vai direto na madeira
def peca(m):
    n = m["numero"]; w = S[n - 1]
    itens = "".join(f"<li>{d('span', C['missoes'][i]['titulo'])}</li>" for i in m["missoes"])
    return f'''<li class="em-peca" id="mundo-{n}">
  <div class="em-arte">{img("../", f"mundo-{n:02d}.webp", 560, 509)}</div>
  <div class="em-tx"><h3><span class="em-n">{n:02d}</span> {vai(w["nome_pt"], w["nome"])}</h3>
    {duas("p", m["tema"]["pt"], m["tema"]["en"], "em-tema")}
    {d("p", m["sabe"], "em-sabe")}
    <ul class="em-missoes">{itens}</ul>
    <a class="em-aula" href="../aulas/{n:02d}/">{vai(f"Ler a aula de {w['nome_pt']}", f"Read the {w['nome']} lesson")}</a>
  </div></li>'''
partes = ""
for a in (1, 2, 3):
    ms = [m for m in C["mundos"] if m["ato"] == a]
    if not ms: continue
    partes += f'<section class="em-ato" aria-labelledby="ato-{a}"><h2 id="ato-{a}"><span>{vai(f"Parte {a}", f"Part {a}")}</span> {vai(ATO[a-1][0], ATO[a-1][1])}</h2>{duas("p", ATO[a-1][2], ATO[a-1][3], "em-frase")}<ol class="em-pecas" start="{ms[0]["numero"]}">{"".join(peca(m) for m in ms)}</ol></section>'
gente = [("hedgehog", 900, 700, "Hedgehog, o ouriço", "Hedgehog", "Diante do susto, vira bola. Depois abre um olho, confere e só então anda.", "When startled, he curls into a ball. Then he opens an eye, checks and only then moves."),
 ("zila", 460, 674, "Dona Zilá, a coruja", "Dona Zilá, the owl", "Mora na casa do telhado que voa. Lê letra miúda e não tem pressa de assinar.", "Lives in the house whose roof blows off. Reads small print and is never in a hurry to sign."),
 ("nico", 540, 641, "Nico, o esquilo", "Nico, the squirrel", "Tem uma oficina, renda que varia e tudo salvo num computador só.", "Has a workshop, an income that varies and everything saved on a single computer.")]
cast = "".join(f'<li>{img("../", f"{g[0]}.webp", g[1], g[2])}<div><h3>{vai(g[3], g[4])}</h3>{duas("p", g[5], g[6])}</div></li>' for g in gente)
perg = [("Preciso saber matemática ou finanças?", "Do I need maths or finance?", "Não. Somar, multiplicar e comparar bastam, e cada palavra nova é explicada na hora. As simulações fazem as contas longas com você.", "No. Adding, multiplying and comparing are enough, and each new word is explained on the spot. The simulations do the long sums with you."),
 ("O jogo indica algum seguro, banco ou investimento?", "Does the game recommend insurance, a bank or an investment?", "Não. Ele não vende, não indica e não recebe de ninguém. Você aprende as perguntas para fazer antes de assinar ou transferir.", "No. It sells nothing, recommends nothing and is paid by no one. You learn which questions to ask before you sign or transfer."),
 ("Já caí em um golpe. O curso serve para mim?", "I've been scammed. Is this course for me?", "Serve, e sem culpa: quem erra é quem aplica o golpe. As missões que tocam no assunto avisam antes, e você pode pausar ou pular. Se aconteceu agora, não espere o curso: conteste já no aplicativo do seu banco.", "Yes, and with no blame: the one at fault is the scammer. Missions on the subject warn you first, and you can pause or skip. If it just happened, don't wait for the course: dispute it now in your bank's app."),
 ("As leis e os prazos estão atualizados?", "Are the laws and deadlines up to date?", "Estão com data e fonte: conferimos em 29/12/2026 o MED do Pix, a Lei 15.040 (contrato de seguro) e os canais oficiais. Prazo muda, então o jogo mostra onde confirmar o de hoje.", "They carry a date and source: on 29 December 2026 we checked Pix's MED, Law 15,040 (insurance contracts) and the official channels. Deadlines change, so the game shows where to confirm today's."),
 ("Tem certificado?", "Is there a certificate?", f"Tem, gratuito, de {HORAS} horas, depois das {len(C['ordem'])} missões e do projeto final. Com a conta opcional, ele ganha um código de verificação.", f"Yes, a free {HORAS}-hour one, after the {len(C['ordem'])} missions and the final project. With the optional account it gets a verification code.")]
saida["ementa/index.html"] = cabeca("../", "ementa/", "Ementa do curso de riscos, seguros e golpes · Hedgehog.risk", "Os 10 mundos do Hedgehog.risk: mapa de riscos, reserva, apólice e franquia, golpe do Pix, pirâmide financeira, MED, backup e plano de continuidade.", curso(URL + "ementa/")) + topo("../") + f'''<section class="capa">
  <div class="capa-tx">
    <h1>{img("../", "logo.webp", 1019, 324, "capa-logo", "")}<span class="visualmente-oculto">Hedgehog.risk: </span><span class="capa-h1">{vai("Curso de riscos, seguros e golpes", "Risk, insurance and scams course")}</span></h1>
    {duas("p", "Enxergue. Meça. Proteja.", "Spot it. Size it. Shield it.", "slogan")}
    {duas("p", "O que seguraria a sua casa se um alfinete soltasse? Numa vila feita de fios, você vai do telhado da Dona Zilá até a rede que protege todo mundo: reserva, seguro, freio contra golpe e plano ensaiado.", "What would hold your home if one pin came loose? In a village made of thread, you go from Dona Zilá's roof to the net that protects everyone: savings, insurance, a brake against scams and a rehearsed plan.", "lead")}
    <p class="acoes"><a class="btn vermelho grande" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn cru" href="#quadro">{vai("Ver os 10 mundos", "See the 10 worlds")}</a></p>
    <ul class="fatos"><li><b>{len(C["ordem"])}</b> {vai("missões", "missions")}</li><li><b>{HORAS} h</b> {vai("de curso", "of course")}</li><li><b>PT · EN</b> {vai("nos dois idiomas", "in both languages")}</li><li><b>R$ 0</b> {vai("com certificado", "certificate included")}</li></ul>
  </div>
  <div class="capa-peca">{img("../", "hedgehog.webp", 900, 700, "", "")}</div>
</section>
<section class="prova" aria-labelledby="prova-t"><div class="prova-tx">
  <h2 id="prova-t">{vai("Puxe o fio: quanto é 10% ao mês?", "Pull the thread: how much is 10% a month?")}</h2>
  {duas("p", "O convite promete pouco por mês, e parece razoável. Mude a promessa e veja no que mil reais teriam de virar em um ano. A linha amarela é o que rende a taxa básica de juros, a Selic (13,75% ao ano em dezembro de 2026).", "The invitation promises a little each month, and it sounds reasonable. Change the promise and see what R$ 1,000 would have to become in a year. The yellow line is what Brazil's base rate, the Selic, pays (13.75% a year in December 2026).")}
  <div class="prova-caixa" data-prova><label for="prova-taxa">{vai("Promessa por mês", "Promise per month")}: <output for="prova-taxa" data-taxa>10%</output></label><input id="prova-taxa" type="range" min="1" max="20" step="1" value="10"></div></div>
  <div class="prova-arte"><div class="quadro" data-fios></div><p data-frase aria-live="polite"></p></div>
  <noscript><p>R$ 1.000 × 1,10<sup>12</sup> = <strong>R$ 3.138</strong></p></noscript>
</section>
<div id="quadro" class="em-quadro">{partes}</div>
<section class="projeto-em"><div>
  <p class="kicker">{vai("Projeto final", "Final project")}</p><h2>{vai("A rede da vila", "The village net")}</h2>
  {duas("p", "Escolha um caso (uma casa, alguém que precisa de cuidado ou um pequeno negócio) e monte o plano de proteção em nove passos sem dica. No meio do caminho acontece algo que **não estava na lista**. Com 75 pontos e nenhum passo essencial perdido, o certificado é seu.", "Choose a case (a home, someone who needs care or a small business) and build its protection plan in nine steps with no hints. Midway, something happens that **was not on the list**. With 75 points and no essential step missed, the certificate is yours.")}
  {duas("p", "**E na sua casa?** O Plano de bolso é uma folha para preencher e imprimir: quem chamar antes de pagar, onde está a cópia dos documentos, onde se encontrar. O que você escreve fica só no seu aparelho.", "**What about your home?** The Pocket plan is a sheet to fill in and print: who to call before paying, where the document copies are, where to meet. What you write stays on your device.")}</div>
  {img("../", "mundo-10.webp", 560, 509)}
</section>
<section class="turma" aria-labelledby="turma-t"><h2 id="turma-t">{vai("Quem vive na vila", "Who lives in the village")}</h2><ul>{cast}</ul></section>
<section class="perguntas papel"><h2>{vai("Perguntas", "Questions")}</h2>{"".join(f"<details><summary>{vai(q[0], q[1])}</summary>{duas('p', q[2], q[3])}</details>" for q in perg)}
  <p class="acoes"><a class="btn vermelho grande" href="../">{vai("Começar pelo mundo 1", "Start with world 1")}</a></p></section>
''' + pe("../")

# ---------- aulas para ler
AVISO = f'<p class="lembrete">{vai("**Aconteceu agora?** Corte o contato e conteste já no aplicativo do seu banco, na área do Pix. Quanto antes, maior a chance. A culpa é de quem aplica o golpe.", "**Did it just happen?** Cut contact and dispute it now in your bank\'s app. The sooner, the better the chance. The scammer is the one to blame.")}</p>'
def aula(m):
    n = m["numero"]; w = S[n - 1]; nome = w["nome_pt"]; corpo = ""
    for k, i in enumerate(m["missoes"], 1):
        x = C["missoes"][i]; q = x["quem"]
        et = next(t for t in x["etapas"] if t["tipo"] in ("escolha", "numero", "multipla", "trecho", "ordenar", "classificar", "lab", "conversa"))
        termos = "".join(f'<dt>{d("span", t["t"])}</dt><dd>{d("span", t["d"])}</dd>' for t in x["termos"])
        corpo += f'''<section class="papel aula-parte" id="{i}">
  <p class="kicker">{vai(f"Parte {k} de {len(m['missoes'])}", f"Part {k} of {len(m['missoes'])}")}</p><h2>{d("span", x["titulo"])}</h2>
  <div class="fala"><img class="fala-ret" src="../../img/retrato-{q}.webp" alt="" width="200" height="200" loading="lazy"><div class="fala-papel"><p class="fala-quem">{vai(*QUEM[q])}</p>{d("div", x["abertura"], "", rico)}</div></div>
  {d("div", x["ideia"], "aula-ideia", rico)}
  <details class="aula-conta"><summary>{vai("Tente antes de abrir: ", "Try before opening: ")}{d("span", et["enunciado"])}</summary>{d("div", et["explica"], "", rico)}</details>
  <div class="aula-termos"><h3>{vai("Palavras novas", "New words")}</h3><dl>{termos}</dl></div>
  <p class="aula-regra"><b>{vai("Para levar no bolso", "To keep in your pocket")}</b> {d("span", x["regra"])}</p>
  <p><a class="btn cru mini" href="../../#/missao/{i}">{vai("Fazer esta missão no jogo", "Do this mission in the game")}</a></p>
</section>'''
    ant = f'<a class="btn cru" href="../{n-1:02d}/">{vai("‹ " + S[n-2]["nome_pt"], "‹ " + S[n-2]["nome"])}</a>' if n > 1 else ""
    prox = f'<a class="btn vermelho" href="../{n+1:02d}/">{vai(S[n]["nome_pt"] + " ›", S[n]["nome"] + " ›")}</a>' if n < len(C['mundos']) else f'<a class="btn vermelho" href="../../">{vai("Ir para o jogo", "Go to the game")}</a>'
    u = f"aulas/{n:02d}/"
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": f"{nome}: {m['tema']['pt']}", "url": URL + u, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "learningResourceType": "Aula", "teaches": m["tema"]["pt"], "image": URL + "img/og.jpg",
          "isPartOf": {"@type": "Course", "name": "Hedgehog.risk · Curso grátis de riscos, seguros e golpes", "url": URL, "description": "Curso gratuito de riscos, seguros e golpes, do zero.", "provider": PROV}, "provider": PROV}
    tit = f"{nome}: {m['tema']['pt'].rstrip('.')} · Hedgehog.risk"
    if len(tit) > 60: tit = f"{nome} · Aula grátis · Hedgehog.risk"
    desc = f"Aula grátis de riscos, seguros e golpes, {n} de 10. " + w["missao"]["pt"].replace("**", "")
    saida[u + "index.html"] = cabeca("../../", u, tit, desc[:155], ld, "article") + topo("../../") + f'''<div class="pagina larga">
  <a class="voltar" href="../">{vai("‹ Todas as aulas", "‹ All lessons")}</a>
  <header class="aula-capa"><div><p class="kicker">{vai(f"Aula {n} de 10", f"Lesson {n} of 10")}</p><h1>{vai(nome, w["nome"])}</h1>{duas("p", m["tema"]["pt"], m["tema"]["en"], "lead")}{d("p", w["missao"])}</div>{img("../../", f"mundo-{n:02d}.webp", 560, 509, "", "")}</header>
{AVISO if n in (6, 7, 8) else ""}{corpo}
  <p class="acoes aula-nav">{ant}{prox}</p>
</div>''' + pe("../../")
for m in C["mundos"]: aula(m)
indice = "".join(f'<li><a href="{m["numero"]:02d}/">{img("../", f"mundo-{m['numero']:02d}.webp", 560, 509)}<b>{m["numero"]}. {vai(S[m["numero"]-1]["nome_pt"], S[m["numero"]-1]["nome"])}</b>{duas("small", m["tema"]["pt"], m["tema"]["en"])}</a></li>' for m in C["mundos"])
saida["aulas/index.html"] = cabeca("../", "aulas/", "Aulas de risco, seguro e golpes para ler · Hedgehog.risk", "As 10 aulas do Hedgehog.risk em texto: mapa de riscos, reserva, apólice, golpe do Pix, pirâmide, MED, backup e plano.",
    {"@context": "https://schema.org", "@type": "ItemList", "name": "Aulas do Hedgehog.risk", "itemListElement": [{"@type": "ListItem", "position": m["numero"], "name": S[m["numero"]-1]["nome_pt"], "url": f"{URL}aulas/{m['numero']:02d}/"} for m in C["mundos"]]}) + topo("../") + f'''<div class="pagina larga"><header class="papel"><h1>{vai("A caixa de linhas do Hedgehog", "Hedgehog's thread box")}</h1>{duas("p", "As mesmas lições do jogo, para ler com calma ou imprimir. As simulações ficam no jogo.", "The same lessons as the game, to read at your own pace or print. The simulations are in the game.", "lead")}<p class="acoes"><a class="btn vermelho" href="../">{vai("Ir para o jogo", "Go to the game")}</a><a class="btn cru" href="../ementa/">{vai("Ver a ementa", "See the syllabus")}</a></p></header>
<ol class="indice">{indice}</ol></div>''' + pe("../")
# ---------- 404 (caminhos absolutos: ela aparece em qualquer endereço)
B = "/hedgehog-risk/"
saida["404.html"] = cabeca(B, "404.html", "Página não encontrada · Hedgehog.risk", "Esta página não existe.", {"@context": "https://schema.org", "@type": "WebPage", "name": "404"}).replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">') + topo(B) + f'''<div class="pagina"><section class="papel perdida">{img(B, "hedgehog-bola.webp", 700, 640, "", "")}<div><p class="kicker">404</p><h1>{vai("Este fio não está preso em nada", "This thread is tied to nothing")}</h1>{duas("p", "O endereço pode ter um erro de digitação. O Hedgehog se enrolou, espiou e não achou nada aqui.", "There may be a typo in the address. Hedgehog curled up, peeked out and found nothing here.")}<p class="acoes"><a class="btn vermelho" href="{B}">{vai("Voltar ao quadro", "Back to the board")}</a><a class="btn cru" href="{B}aulas/">{vai("Ver as aulas", "See the lessons")}</a></p></div></section></div>''' + pe(B)

errado = []
for cam, txt in saida.items():
    f = RAIZ / cam
    if "--conferir" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != txt: errado.append(cam)
    else:
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(txt, encoding="utf-8")
if errado: sys.exit("fora de dia (rode python3 ferramentas/gerar_paginas.py): " + ", ".join(errado))
print(f"{len(saida)} páginas " + ("em dia" if "--conferir" in sys.argv else "geradas"))
