"""Hedgehog.risk: peças de tela no mesmo material. Botão = fio enrolado entre pregos; opção = cartão preso; selo = mandala de fio; e o nome do jogo."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fio import *
from bichos import ate, tons, luz
def papel(w, h, tom=(247, 238, 218), semente=2):
    r = np.random.default_rng(semente); v = 1 + ruido(h, w, .7, .7, r) * .012 + ruido(h, w, 14, 14, r) * .008; a = np.array(tom, np.float32) * v[..., None]
    f = (ruido(h, w, .5, 5, r) > 3) * 14 + (ruido(h, w, 5, .5, r) > 3) * 14; return Image.fromarray(np.clip(a - f[..., None], 0, 255).astype(np.uint8), "RGB")
def botao(cor, w=240, h=112):
    """Novelo chato: fio enrolado na vertical, claro em cima e escuro embaixo, preso por dois pregos. Nove fatias: 36 px de cada lado."""
    q = Quadro(w, h, 3, 4, 3.1); m = 9; x = m + 6
    while x < w - m - 4:
        y0, y1 = 9 + q.r.uniform(-1, 1), h - 15 + q.r.uniform(-1, 1); k = q.r.uniform(-.05, .05); C = mistura(cor, "claro", .05 + k) if k > 0 else mistura(cor, "escuro", -k)
        q.fio((x, y0), (x, y1), C, 3.2, .03); x += 2.9
    S = q._img(); H = S.shape[0]; t = np.linspace(0, 1, H)[:, None]; lum = 1.0 + .16 * np.exp(-((t - .16) / .1) ** 2) - .42 * np.clip((t - .66) / .34, 0, 1) ** 1.6 - .3 * np.clip((.1 - t) / .1, 0, 1)
    S[..., :3] = np.clip(S[..., :3] * lum[..., None], 0, S[..., 3:4]); q.sup.flush(); q.camadas = [(S, 3.4)]; q._nova()
    for px in (m, w - m):
        for py in (26, h - 32): q.cabeca((px, py), "cinza", 5.2)
    return q
def cartao(tipo, w=240, h=112):
    """Tira de papel presa por alfinetes; escolhida, ganha fio em volta dos pregos."""
    q = Quadro(w, h, 3, 8, 3); c = q.c; r = 5; P = []
    for x in range(8, w - 7, 6): P.append((x, 8 + q.r.uniform(-.7, .7)))
    for y in range(8, h - 13, 6): P.append((w - 8 + q.r.uniform(-.7, .7), y))
    for x in range(w - 8, 7, -6): P.append((x, h - 14 + q.r.uniform(-.7, .7)))
    for y in range(h - 14, 7, -6): P.append((8 + q.r.uniform(-.7, .7), y))
    tom = {"opc": (250, 242, 224), "sel": (255, 236, 184), "certa": (217, 236, 232), "errada": (250, 220, 208), "placa": (38, 28, 23)}[tipo]
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.set_source_rgb(*[v / 255 for v in tom]); c.fill_preserve(); c.set_line_width(.8); c.set_source_rgba(.35, .22, .12, .5); c.stroke(); q.nivel(1.4)
    cor = {"opc": None, "sel": "amarelo", "certa": "petroleo", "errada": "vermelho", "placa": "amarelo"}[tipo]; a, b, C, D = (14, 14), (w - 14, 14), (w - 14, h - 20), (14, h - 20)
    if cor:
        for o in (0, 3.2):
            for p, s in ((a, b), (b, C), (C, D), (D, a)):
                n = (0, o) if p[1] == s[1] else (o, 0); q.fio((p[0] + n[0], p[1] + n[1]), (s[0] + n[0], s[1] + n[1]), cor, 2.8)
    for p in (a, b, C, D): q.cabeca(p, cor or "cinza", 5 if cor else 3.8)
    return q
def moldura(w=240, h=240):
    """Costura em volta das folhas grandes: dois trilhos de prego e o fio em zigue-zague. O passo fecha na repetição."""
    q = Quadro(w, h, 3, 6, 2.2); a, b, p = 9, 21, 12
    for lado in range(4):
        for i in range(20):
            for k, c in ((1, "petroleo"), (-1, "vermelho")):
                x0, x1 = i * p, (i + k) * p + 0
                if x1 < 0 or x1 > w: continue
                A, B = [(x0, a), (x1, b)]; T = {0: lambda u, v: (u, v), 1: lambda u, v: (w - v, u), 2: lambda u, v: (w - u, h - v), 3: lambda u, v: (v, h - u)}[lado]
                if all(9 <= z <= w - 9 for z in (x0, x1)): q.fio(T(*A), T(*B), c, 2.1)
    q.nivel(1.5)
    for lado in range(4):
        for i in range(1, 20):
            T = {0: lambda u, v: (u, v), 1: lambda u, v: (w - v, u), 2: lambda u, v: (w - u, h - v), 3: lambda u, v: (v, h - u)}[lado]
            q.prego(T(i * p, a), 2.4); q.prego(T(i * p, b), 2.4) if 1 < i < 19 else None
    for p_ in ((12, 12), (w - 12, 12), (w - 12, h - 12), (12, h - 12)): q.cabeca(p_, "amarelo", 7.5)
    return q
def glifos(txt, tam, x, y):
    """Contorno das letras (Zilla Slab, a mesma fonte do jogo) em pontos."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    F = TTFont(Path(__file__).resolve().parents[2] / "fontes" / "zilla-slab-latin-700-normal.woff2"); gs, cm, k = F.getGlyphSet(), F.getBestCmap(), tam / F["head"].unitsPerEm; out = []; X = x
    for ch in txt:
        g = gs[cm[ord(ch)]]; pen = DecomposingRecordingPen(gs); g.draw(pen); L = []
        for op, a in pen.value:
            if op == "moveTo": L.append([a[0]])
            elif op == "lineTo": L[-1].append(a[0])
            elif op == "curveTo": p = [L[-1][-1], *a]; L[-1] += [tuple((1 - t) ** 3 * p[0][i] + 3 * t * (1 - t) ** 2 * p[1][i] + 3 * t * t * (1 - t) * p[2][i] + t ** 3 * p[3][i] for i in (0, 1)) for t in np.linspace(.125, 1, 8)]
            elif op == "qCurveTo":
                off = list(a[:-1]); ini = L[-1][-1]
                for j, c in enumerate(off):
                    fim = a[-1] if j == len(off) - 1 else tuple((c[i] + off[j + 1][i]) / 2 for i in (0, 1)); L[-1] += [tuple((1 - t) ** 2 * ini[i] + 2 * t * (1 - t) * c[i] + t * t * fim[i] for i in (0, 1)) for t in np.linspace(.2, 1, 5)]; ini = fim
        out.append((ch, [[(px * k + X, y - py * k) for px, py in l] for l in L if len(l) > 2])); X += g.width * k * 1.03
    return out, X
def logo():
    q = Quadro(1120, 400, 2, 12, 2.1); G, fim = glifos("Hedgehog", 218, 26, 206); G2, _ = glifos(".risk", 158, 640, 362); area = lambda l: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(l, l[1:] + l[:1])))
    cs = ["cru", "amarelo", "cru", "ceu", "cru", "amarelo", "cru", "ceu"]
    for i, (ch, L) in enumerate(G + G2):
        c = (222, 72, 58) if i >= 8 else "claro"; L = sorted(L, key=area, reverse=True); fora = [L[0]] + [l for l in L[1:] if ch == "i"]; furos = [] if ch == "i" else L[1:]
        for l in fora:
            M = area(l); N = reparte(l, 7.5); F = [p for f in furos for p in reparte(f, 7.5)]
            if ch == ".": x, y = np.mean([p[0] for p in l]), np.mean([p[1] for p in l]); q.cabeca((x, y), "amarelo", 14); continue
            q.encher(l, lambda x, y: .42, luz(["claro", c, c, mistura(c, "castanho", .3)], x0 := np.mean([p[0] for p in l]), np.mean([p[1] for p in l]), 0, 1 / 150), int(M / 72), 7.5, jit=.42, maxl=95, furos=furos, pregos=N + F, pula=1); q.contorno(l, mistura(c, "claro", .3) if i >= 8 else "cru", 7.5, 1, 2.4); [q.contorno(f, "cru", 7.5, 1, 2.4) for f in furos]; q.pregos(N + F, 2.1)
    q.nivel(3); return q
# selos: mandalas de n pregos com salto s, cada uma de um jeito, e um alfinete por ponta
SELOS = {"primeira": (12, 5, "amarelo", "vermelho", 4), "ato-1": (18, 7, "vermelho", "cru", 3), "ato-2": (24, 7, "petroleo", "amarelo", 4), "ato-3": (30, 11, "amarelo", "petroleo", 6), "transferir": (16, 7, "ceu", "vermelho", 8), "calibrado": (32, 9, "cru", "vermelho", 4), "revisao": (20, 9, "petroleo", "cru", 5), "sequencia": (15, 4, "vermelho", "amarelo", 3),
         "projeto": (36, 13, "amarelo", "vermelho", 9), "freio": (24, 11, "vermelho", "claro", 6), "bolso": (28, 9, "ceu", "amarelo", 7), "regras": (22, 9, "cru", "petroleo", 2), "ouvinte": (26, 11, "folha", "cru", 13)}
def selo(n, s, a, b, k):
    q = Quadro(240, 240, 2, 3, 1.9); C = 120; N = elipse(C, C, 98, 98, -1.5708, n * 2)
    for i in range(n * 2): q.fio(N[i], N[(i + s * 2 - 1) % (n * 2)], a, 1.9)
    for i in range(n * 2): q.fio(N[i], N[(i + s) % (n * 2)], mistura(a, "escuro", .25), 1.6)
    q.pregos(N, 2.2); q.nivel(2.6); M = elipse(C, C, 60, 60, -1.5708, 48); st = 48 // 2 - (k % 5) * 2 - 1
    for i in range(48): q.fio(M[i], M[(i + st) % 48], b, 2)
    q.pregos(M, 2); q.nivel(2.6)
    for i in range(k): t = i * 2 * math.pi / k - math.pi / 2; q.cabeca((C + 98 * math.cos(t), C + 98 * math.sin(t)), ["vermelho", "amarelo", "claro", "petroleo"][i % 4] if k > 4 else b, 7.5)
    q.cabeca((C, C), a if a != "cru" else "vermelho", 13); return q
def voz(S=2):
    """A Voz Desconhecida: um telefone fora do gancho, com o fio enrolado e solto. Ninguém aparece."""
    q = Quadro(400, 360, S, 14, 2)
    # o gancho: dois bocais grandes ligados por um arco
    arco = [(72, 150), (92, 104), (140, 74), (200, 66), (260, 74), (308, 104), (328, 150), (290, 160), (278, 134), (236, 114), (200, 110), (164, 114), (128, 130), (110, 160)]
    cor = luz(["claro", "cru", "cru", "areia"], 200, 90, .001, 1 / 160)
    def peca(P, ang, cor, n, passo, borda):
        N = q.encher(P, ang, cor, n, passo, jit=.05); q.contorno(P, borda, passo, 1, 2.4); q.pregos(N, 2.3)
    peca([(x, y + 14) for x, y in arco], ate(200, 300), cor, 300, 9, "areia"); q.nivel(3)
    for x in (84, 316):
        B = [(x - 34, 142), (x + 34, 142), (x + 46, 204), (x - 46, 204)]; peca(B, lambda *_: 1.57, cor, 110, 8, "areia"); q.nivel(3)
        for dx in (-18, 0, 18): q.cabeca((x + dx, 176), "vermelho", 5)
    # o fio enrolado
    mola = [(200 + 62 * math.sin(t * .09) + 17 * math.cos(t), 226 + t * 2.0 + 13 * math.sin(t)) for t in np.linspace(0, 44, 230)]
    for o in (-1.6, 1.6): q.linha([(x + o, y) for x, y in mola], "vermelho", 3.4)
    q.cabeca(mola[-1], "amarelo", 7); q.linha([(316, 198), (300, 220), (250, 226), (217, 226)], "vermelho", 5)
    q.nivel(3); return q
