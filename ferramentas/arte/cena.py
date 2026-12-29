"""Hedgehog.risk: a cena de abertura. O vento leva o telhado; os fios que aguentam são os presos em pregos diferentes."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fio import *
from bichos import ate, tons, luz, ouriço, zila, nico
DY = 100
def agua(q, rio):
    """Fios quase deitados, prego a prego nas margens; a luz fica em cima."""
    import cairo
    c = q.c; c.save(); c.move_to(*rio[0]); [c.line_to(*p) for p in rio[1:]]; c.close_path(); c.clip()
    cor = luz(["ceu", "petroleo", "petroleo", (16, 84, 92)], 800, 725, 0, 1 / 120)
    for _ in range(1500):
        x, y = q.r.uniform(-120, 1660), q.r.uniform(640, 800); l = q.r.uniform(60, 170); a = .09 * math.sin(x / 90) + q.r.gauss(0, .05); q.fio((x, y), (x + l * math.cos(a), y + l * math.sin(a)), cor(x, y, q.r), 2.1)
    c.restore(); q.pregos(reparte(rio[:70], 14, False), 2.4)
def cena(S=1.5):
    q = Quadro(1600, 960, S, 21, 1.9); r = q.r
    # sol: estrela de 48 pregos
    N = elipse(1488, 118, 68, 68, 0, 48)
    for s, c in ((17, "amarelo"), (21, (222, 150, 36)), (13, (246, 200, 90))): [q.fio(N[i], N[(i + s) % 48], c, 2.4) for i in range(48)]
    q.pregos(N)
    for i in range(24):
        a = i * math.pi / 12 + .06; l = 106 if i % 2 else 95; p, p2 = [(1488 + k * math.cos(a), 118 + k * math.sin(a)) for k in (78, l)]; q.fio(p, p2, "amarelo", 3.4); q.prego(p); q.cabeca(p2, "amarelo", 4)
    q.nivel(3)
    # vento: feixes de retas que viram espiral, sempre presos nas duas pontas
    for (x, y, R0, comp) in ((1180, 120, 74, 420), (1050, 262, 50, 300)):
        E = [(x + R0 * (1 - t * .72) * math.cos(-1.57 + t * 9.2), y + R0 + R0 * (1 - t * .72) * math.sin(-1.57 + t * 9.2)) for t in np.linspace(0, 1, 40)]
        for o in range(5): q.linha([(x - comp + o * 26, y + o * 7), (x - 30, y + o * 5)] + [(px, py + o * 5 * (1 - i / 40)) for i, (px, py) in enumerate(E[1::2])], ["ceu", "claro", "petroleo", "ceu", "claro"][o], 2.4)
        q.pregos([(x - comp + o * 26, y + o * 7) for o in range(5)]); q.pregos(E[1::2], 2.2)
    q.nivel(3)
    q.c.translate(0, DY); tr = q.mascara
    # morros em curva de retas: dois feixes de pregos no chão e na crista
    def morro(x0, x1, y, alt, cs, n=70):
        crista = [(x0 + (x1 - x0) * t, y - alt * math.sin(math.pi * t) ** .8) for t in np.linspace(0, 1, n)]; chao = [(x0 + (x1 - x0) * t, y) for t in np.linspace(0, 1, n)]
        for d, c in ((16, 0), (-16, 1), (7, 2)):
            for i in range(n):
                if 0 <= i + d < n: q.fio(chao[i], crista[i + d], cs[c], 2.3)
        q.pregos(crista); q.nivel(3)
    morro(-60, 720, 664, 222, [(74, 98, 56), "folha", (56, 78, 50)]); morro(900, 1680, 668, 280, [(74, 98, 56), (56, 78, 50), "folha"]); morro(380, 1240, 668, 170, ["folha", (138, 150, 74), (74, 98, 56)])
    # a árvore da coruja: tronco que nasce no morro, galho que sustenta e copa de fios
    tronco = [(1512, 690), (1522, 520), (1512, 372), (1532, 362), (1548, 440), (1556, 540), (1572, 690)]; N = q.encher(tronco, lambda x, y: 1.52, tons("castanho", "marrom", "ferrugem"), 260, 9, jit=.1); q.pregos(N, 2.3)
    galho = [(1528, 484), (1400, 466), (1268, 459), (1266, 449), (1400, 450), (1530, 456)]; N = q.encher(galho, lambda x, y: .06, tons("castanho", "marrom"), 170, 9, jit=.08); q.pregos(N, 2.3); q.nivel(3)
    for cx, cy, R in ((1580, 372, 74), (1506, 342, 52), (1586, 292, 52)):
        F = elipse(cx, cy, R, R * .9, .2, 40)
        for s_, c in ((15, "folha"), (18, (74, 98, 56)), (12, (138, 150, 74))): [q.fio(F[i], F[(i + s_) % 40], c, 2.3) for i in range(40)]
        q.pregos(F, 2.3)
    q.nivel(3)
    # rio de retas, e na frente a margem onde os bichos ficam
    rio = spline([(-60, 664), (260, 654), (620, 670), (980, 656), (1330, 670), (1660, 658), (1660, 780), (800, 790), (-60, 780)]); agua(q, rio)
    margem = [(-60, 760)] + [(x, 752 + 12 * math.sin(x / 210)) for x in range(-20, 1660, 20)] + [(1660, 900), (-60, 900)]
    n = 118; topo = [(x, 752 + 12 * math.sin(x / 210)) for x in np.linspace(-30, 1630, n)]; pe = [(x, 872) for x in np.linspace(-30, 1630, n)]
    for d, c in ((0, "castanho"), (5, "areia"), (-5, "castanho"), (3, (180, 140, 90)), (-3, "marrom"), (1, "marrom"), (-1, "areia"), (2, "castanho"), (-2, (180, 140, 90))):
        for i in range(n):
            if 0 <= i + d < n: q.fio(topo[i], pe[i + d], c, 2.6); q.fio(((topo[i][0] + topo[min(n - 1, i + 1)][0]) / 2, topo[i][1] + 2), pe[i + d], c, 2.4)
    q.pregos(topo, 2.6); q.nivel(4)
    # as casas
    def casa(x, y, w, h, tel, par, sol=0):
        N = q.encher([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], ate(x + w / 2, y + 90), luz([mistura(par, "claro", .4), par, mistura(par, "castanho", .35)], x + w / 2, y - h / 2, .002, 1 / h / 1.2), int(w * 2.1), 9, jit=.05); q.pregos(N, 2.3); q.nivel(3)
        P = [(x - 24, y - h), (x + w / 2, y - h - w * .5), (x + w + 24, y - h)]
        if not sol: N = q.encher(P, ate(x + w / 2, y - h - w * .5 - 6), luz([mistura(tel, "claro", .2), tel, mistura(tel, "escuro", .3)], x + w / 2, y - h - 30, .002, 1 / w * 1.6), int(w * 1.7), 9, jit=.05); q.pregos(N, 2.3); q.nivel(3)
        D = [(x + w * .4, y), (x + w * .4, y - h * .62), (x + w * .62, y - h * .62), (x + w * .62, y)]; N = q.encher(D, lambda *_: 1.55, tons("castanho", "marrom", "ferrugem"), 60, 8); q.pregos(N, 2)
        for jx in (.12, .74): J = [(x + w * jx, y - h * .4), (x + w * jx, y - h * .72), (x + w * (jx + .16), y - h * .72), (x + w * (jx + .16), y - h * .4)]; N = q.encher(J, ate(x + w * (jx + .08), y - h * .56), tons("amarelo", "claro"), 44, 7); q.pregos(N, 2)
        q.cabeca((x + w * .58, y - h * .3), "amarelo", 4.5); q.nivel(3)
    casa(1300, 668, 150, 104, "amarelo", "cru")
    casa(716, 666, 236, 150, "vermelho", "cru", 1)
    # o telhado que o vento levanta e os fios que o seguram
    T = [(676, 470), (828, 318), (1010, 402)]; N = q.encher(T, ate(828, 312), luz([mistura("vermelho", "claro", .25), "vermelho", "vermelho", (140, 32, 28)], 830, 400, .001, 1 / 170), 420, 9, jit=.05); q.contorno(T, (140, 32, 28), 9, 1, 2.6); q.pregos(N, 2.4); q.nivel(6)
    for a, b, c in (((690, 466), (676, 748), "vermelho"), ((752, 448), (716, 526), "cru"), ((880, 424), (900, 526), "amarelo"), ((1000, 404), (1076, 652), "petroleo")):
        for o in (-1.6, 1.6): q.fio((a[0] + o, a[1]), (b[0] + o, b[1]), c, 3.6)
        q.cabeca(a, c, 8); q.cabeca(b, c, 9)
    solto = spline([(960, 412), (996, 470), (964, 512), (1006, 548), (984, 590)], False, 7); q.linha(solto, "cru", 3.6); q.cabeca((960, 412), "cru", 8); q.nivel(4)
    arr = q.juntar()
    return para_pil(arr)
if __name__ == "__main__":
    im = cena(1.5); im.save("/tmp/arte/cena-fundo.png"); b = madeira(1600, 960, 7, 3, luz=.3).resize(im.size).convert("RGBA"); b.alpha_composite(im)
    for f, x, y, w in ((ouriço, 240, 590, 480), (zila, 1288, 322, 184), (nico, 1070, 560, 300)):
        s = f(S=2); p = s.salvar(None, s.w * 2); k = 1.5; p = p.resize((int(w * k), int(w * k * p.height / p.width)), Image.LANCZOS); b.alpha_composite(p, (int(x * k), int(y * k)))
    b.convert("RGB").resize((1600, 960), Image.LANCZOS).save("/tmp/arte/cena.png")
