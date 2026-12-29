"""Hedgehog.risk: peças para escrever as missões em Python, com português e inglês lado a lado.
Um texto escrito "português || inglês" vira {"pt", "en"} na hora de gerar (função bi).
Os arquivos ato1.py … ato3.py usam estas peças; gerar_conteudo.py junta tudo em conteudo/jogo.json."""

def L(pt, en): return {"pt": pt, "en": en}
def bi(x):
    if isinstance(x, str):
        if " || " not in x: return x
        p = x.split(" || "); assert len(p) == 2, x
        return {"pt": p[0].strip(), "en": p[1].strip()}
    if isinstance(x, dict): return {k: bi(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [bi(v) for v in x]
    return x

# ---------- contextos ----------
def recibos(*itens): return {"tipo": "recibos", "itens": [{"rot": r, "val": v} for r, v in itens]}
def tabela(colunas, linhas, legenda=None): return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None): return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}
def ficha(titulo, *linhas): return {"tipo": "ficha", "titulo": titulo, "linhas": [list(x) for x in linhas]}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, ctx=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": list(pistas)}
    if ctx: d["contexto"] = ctx if isinstance(ctx, list) else [ctx]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d
_giro = [0]
def girar(certas, erradas):
    """Põe a certa numa posição que gira (A, B, C, A...); sem isso, quem escreve tende a pôr a certa no começo."""
    alvo = _giro[0] % (len(erradas) + 1); _giro[0] += 1
    return erradas[:alvo] + certas + erradas[alvo:]
def escolha(enunciado, certa, erradas, explica, pistas, ctx=None, apoio=None):
    """certa = (texto, porquê); erradas = [(texto, porquê)]"""
    f = lambda o, c: {"texto": o[0], "certa": c, "porque": o[1]}
    return _base("escolha", enunciado, explica, pistas, ctx, apoio=apoio, opcoes=girar([f(certa, True)], [f(e, False) for e in erradas]))
def multipla(enunciado, opcoes, explica, pistas, ctx=None, apoio=None):
    """opcoes = [(texto, vale?)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, ctx, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])
def classificar(enunciado, categorias, itens, explica, pistas, ctx=None, apoio=None):
    ids = {c[0] for c in categorias}; assert {i[1] for i in itens} <= ids, enunciado
    return _base("classificar", enunciado, explica, pistas, ctx, apoio=apoio, categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])
def ordenar(enunciado, itens, explica, pistas, ctx=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, ctx, apoio=apoio, itens=itens)
def numero(enunciado, resposta, explica, pistas, ctx=None, unidade=None, tolerancia=0.05, rotulo=None, dica=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, ctx, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia, rotulo=rotulo, dicaErro=dica)
def conversa(enunciado, contato, canal, passos, conferindo, sinais, explica, pistas, verdadeira=False, ctx=None, fim=None, titulo_sinais=None, retrato=None):
    """passos = [([mensagens], [(texto, efeito, retorno)])]; efeito: segue, fim ou cai. Parar e conferir existe em todos os passos.
    Conversa de apoio (com alguém que se conhece): conferindo=None tira esse botão, e fim e titulo_sinais trocam os títulos do final."""
    for i, (_, ops) in enumerate(passos):
        assert all(o[1] in ("segue", "fim", "cai") for o in ops) and (i < len(passos) - 1 or all(o[1] != "segue" for o in ops)), enunciado
    return _base("conversa", enunciado, explica, pistas, ctx, contato=contato, canal=canal, verdadeira=verdadeira, conferindo=conferindo, sinais=sinais, fimTitulo=fim, sinaisTitulo=titulo_sinais, retrato=retrato,
        passos=[{"msgs": [{"t": m} for m in ms], "opcoes": [{"texto": o[0], "efeito": o[1], "retorno": o[2]} for o in ops]} for ms, ops in passos])
def trecho(enunciado, documento, clausulas, veredictos, explica, pistas, ctx=None):
    """clausulas = [(número, título, texto, certa?, porquê se errada)]; veredictos = [(texto, certo?, porquê)]"""
    assert sum(1 for c in clausulas if c[3]) == 1 and sum(1 for v in veredictos if v[1]) == 1, enunciado
    return _base("trecho", enunciado, explica, pistas, ctx, documento=documento,
        clausulas=[{"n": c[0], "titulo": c[1], "texto": c[2], "certa": c[3], **({"porque": c[4]} if len(c) > 4 else {})} for c in clausulas],
        veredictos=[{"texto": v[0], "certa": v[1], **({"porque": v[2]} if len(v) > 2 else {})} for v in veredictos])

# ---------- bancada ----------
MODELOS = {"trama", "anos", "reserva", "apolice", "caixa"}
def meta(t, c, erro=None): return {"t": t, "c": list(c), **({"erro": erro} if erro else {})}
def din(id, rot, ini, passo=100, **k): return {"id": id, "rot": rot, "tipo": "dinheiro", "ini": ini, "passo": passo, **k}
def qtd(id, rot, ini, passo=1, un=None, **k): return {"id": id, "rot": rot, "tipo": "num", "ini": ini, "passo": passo, **({"un": un} if un else {}), **k}
def opc(id, rot, ini, ops, **k): return {"id": id, "rot": rot, "tipo": "opc", "ini": ini, "ops": [list(o) for o in ops], **k}
def liga(id, rot, ini=False, nota=None): return {"id": id, "rot": rot, "tipo": "liga", "ini": ini, **({"nota": nota} if nota else {})}
def fio(id, nome, custo, apoio, *segura, fixo=False): return {"id": id, "nome": nome, "custo": custo, "apoio": apoio, "segura": list(segura), **({"fixo": True} if fixo else {})}
def ameaca(id, nome, perda): return {"id": id, "nome": nome, "perda": perda}
def _br(x): return f"{x:,.0f}".replace(",", ".")
def campos_fios(fios):
    """uma chave por fio, com o preço e onde ele se apoia"""
    return [liga("f_" + f["id"], f["nome"], False, f"R$ {_br(f['custo'])} || R$ {f['custo']:,.0f}" if f["custo"] else "sem custo || no cost") for f in fios if not f.get("fixo")]
def queda(apoios, ini="nada", rot="Alfinete que solta || Pin that comes loose"): return opc("queda", rot, ini, [("nada", "Nenhum || None"), *[(k, v) for k, v in apoios.items()]])
def lab(enunciado, modelo, cenario, metas, solucao, explica, pistas, apoio=None):
    assert modelo in MODELOS, modelo
    ids = {c["id"] for c in cenario["campos"]}; assert set(solucao) <= ids, (enunciado, set(solucao) - ids)
    return _base("lab", enunciado, explica, pistas, None, apoio=apoio, modelo=modelo, cenario=cenario, metas=metas, solucao=solucao)

def termo(t, d): return {"t": t, "d": d}
QUEM = ("hedgehog", "zila", "nico")
def missao(id, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, resumo, desafio=False, aparte=None, tema=None):
    """tema: aviso antes de missão que fala de golpe ou perda (pode pular ou pausar)"""
    assert quem in QUEM and all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": int(id[1:3]), "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": [termo(*t) for t in termos],
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao, "resumo": resumo}
    if desafio: d["desafio"] = True
    if tema: d["tema"] = tema
    if aparte: assert aparte[0] in QUEM and aparte[0] != quem, id; d["aparte"] = {"quem": aparte[0], "texto": aparte[1]}
    return bi(d)

ATOS = [{"nome": L("Alfinete", "Pin")}, {"nome": L("Linha", "Thread")}, {"nome": L("Nó", "Knot")}]
MUNDOS = [
    (1, "Pins", "alfinetes", L("Valor, ameaça, chance e impacto", "Value, threat, chance and impact")),
    (2, "Tension", "tensao", L("Média, pior caso e evento raro", "Average, worst case and rare event")),
    (3, "Four Threads", "quatro-fios", L("Evitar, reduzir, transferir, aceitar", "Avoid, reduce, transfer, accept")),
    (4, "Cushion", "almofada", L("Reserva: tamanho, acesso e reposição", "Reserve: size, access and refilling")),
    (5, "Policy", "apolice", L("Seguro: cobertura, franquia e recusa", "Insurance: cover, excess and refusal")),
    (6, "Hook", "anzol", L("Golpes por pressão e como conferir", "Pressure scams and how to check")),
    (7, "Tower", "torre", L("Promessa de rendimento e pirâmide", "Promised returns and pyramids")),
    (8, "First Hours", "primeiras-horas", L("Depois do golpe: a ordem certa", "After the scam: the right order")),
    (9, "Backup", "copia", L("Cópias, chuva forte e continuidade", "Copies, heavy rain and continuity")),
    (10, "Net", "rede", L("Um plano de proteção que se sustenta", "A protection plan that holds")),
]
