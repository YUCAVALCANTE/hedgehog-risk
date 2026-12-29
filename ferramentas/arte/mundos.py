"""Hedgehog.risk: as dez figuras do quadro da vila, cada uma em três estados: pregos, poucos fios e figura inteira."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fio import *
from bichos import ate, tons, luz
W, H = 440, 400
class Parcial(Quadro):
    """parte = quanto dos fios já foi esticado (0, um pouco ou tudo). Os pregos aparecem sempre."""
    def __init__(self, parte=1, w=W, h=H, S=2, semente=3): super().__init__(w, h, S, semente, 1.7); self.parte = parte; self.sorte = random.Random(5)
    def fio(self, *a, **k):
        if self.parte >= 1 or self.sorte.random() < self.parte: super().fio(*a, **k)
    def cabeca(self, p, cor, r=8): super().cabeca(p, cor, r) if self.parte >= 1 else self.prego(p, 2.8)
    def peca(self, poly, d, cor, n, passo=9, borda=None, jit=.05, r=2.4, furos=()):
        N = reparte(poly, passo)
        if self.parte > 0: self.encher(poly, d, cor, n, passo, jit=jit, furos=furos)
        if borda and self.parte > 0: self.contorno(poly, borda, passo, 1, 2.4)
        self.pregos(N, r); return N
R = math.radians
def pins(q):
    q.peca([(96, 356), (96, 196), (344, 196), (344, 356)], ate(220, 470), luz(["claro", "cru", "cru", "areia"], 200, 260, .001, 1 / 200), 420, 10, "areia"); q.nivel(3)
    q.peca([(292, 150), (292, 74), (326, 74), (326, 172)], lambda *_: 1.57, tons("castanho", "marrom"), 60, 9); q.nivel(3)
    q.peca([(62, 200), (220, 66), (378, 200)], ate(220, 60), luz(["vermelho", "vermelho", (150, 34, 28)], 200, 150, .001, 1 / 160), 330, 9, (150, 34, 28)); q.nivel(3)
    q.peca([(196, 356), (196, 258), (246, 258), (246, 356)], lambda *_: 1.5, tons("petroleo", (16, 84, 92)), 100, 8, "petroleo")
    for x in (120, 278): q.peca([(x, 288), (x, 238), (x + 46, 238), (x + 46, 288)], ate(x + 23, 263), tons("ceu", "claro", "ceu"), 70, 8, "castanho")
    q.nivel(3)
    for p, c in (((112, 214), "amarelo"), ((326, 214), "vermelho"), ((220, 108), "claro"), ((238, 310), "amarelo"), ((309, 78), "petroleo"), ((143, 262), "vermelho")): q.cabeca(p, c, 9)
def tension(q):
    for k, (x0, amp) in enumerate(((14, 34), (74, 42))):  # as pequenas, quase todo dia
        P = spline([(x0, 340), (x0 + 24, 340 - amp), (x0 + 58, 336 - amp * .7), (x0 + 78, 344), (x0 + 60, 356), (x0 + 20, 356)]); q.peca(P, ate(x0 + 30, 420), tons("ceu", "petroleo"), 90, 8)
    q.nivel(3)
    onda = spline([(128, 352), (176, 316), (208, 230), (228, 130), (286, 62), (362, 60), (410, 108), (406, 156), (376, 128), (338, 132), (318, 176), (330, 240), (372, 302), (424, 340), (420, 360), (270, 366)])
    q.peca(onda, lambda x, y: math.atan2(y - 420, x - 120) + .5, luz(["ceu", "petroleo", "petroleo", (14, 74, 84)], 290, 190, .0012, 1 / 300, .2), 760, 9, "ceu", .1); q.nivel(3)
    for i, a in enumerate(np.linspace(-2.9, .75, 15)): x, y = 330 + 82 * math.cos(a) * .98, 118 + 64 * math.sin(a); q.fio((x, y), (x + 22 * math.cos(a), y + 22 * math.sin(a)), "claro", 3); q.cabeca((x + 24 * math.cos(a), y + 24 * math.sin(a)), "claro", 5)
def four(q):
    C = (220, 214); B = [38, 129, 220, 311, 402]; cor = ["vermelho", "amarelo", "petroleo", "cru"]
    q.linha([(220, 70), (220, 330)], "castanho", 6); cabo = [(238 - 18 * math.cos(t), 336 + 20 * math.sin(t)) for t in np.linspace(0, 3.3, 14)]; [q.linha([(x + o, y + o * .3) for x, y in cabo], c, 4) for o, c in ((-3, "castanho"), (3, "castanho"), (0, "areia"))]; q.pregos(cabo[::4] + cabo[-1:] if q.parte > 0 else cabo + [(220, y) for y in range(226, 336, 11)], 2.4); q.nivel(3)
    for i in range(4):
        a, b = B[i], B[i + 1]; m = (a + b) / 2; topo = lambda x: 214 - 142 * math.sqrt(max(0, 1 - ((x - 220) / 182) ** 2))
        k = [.36, .64][0]; ea = lambda t, x: (220 + (x - 220) * math.sin(t * math.pi / 2), 214 - 142 * math.cos(t * math.pi / 2))
        P = [ea(t, a) for t in np.linspace(0, 1, 14)] + spline([(a, 214), (m, 192), (b, 214)], False, 8) + [ea(t, b) for t in np.linspace(1, 0, 14)]
        q.peca(P, ate(220, 66), luz([mistura(cor[i], "claro", .25), cor[i], cor[i], mistura(cor[i], "escuro", .3)], m, 150, .001, 1 / 170), 230, 9, mistura(cor[i], "escuro", .3), .03)
    q.nivel(3); q.cabeca((220, 70), "claro", 8)
    for i, x in enumerate(B): q.cabeca((x, 214), "claro", 6)
def cushion(q):
    C = (220, 232)
    for s, a in ((-1, -.5), (1, .5), (0, 0)): pass
    G = [(196, .9), (260, .95), (228, .8)]
    ang = np.linspace(0, math.pi, 7); L = lambda t, u: (220 - 168 * math.cos(t) * (1 - .0 * u) * math.sin(u) ** .8, 232 - 112 * math.cos(u) * (1 if True else 1))
    U = np.linspace(.04, math.pi - .04, 26)
    for i in range(6):
        P = [L(ang[i], u) for u in U] + [L(ang[i + 1], u) for u in U[::-1]]; q.peca(P, lambda *_: 1.57 + (2.5 - i) * .12, luz([(226, 96, 74), "vermelho", "vermelho", (128, 28, 26)], 220, 215, .0012, 1 / 230, .16), 190, 9, (120, 26, 24), .06)
    q.nivel(3)
    for a in np.linspace(math.pi * .02, math.pi * 1.98, 8): t = (220 + 74 * math.cos(a), 136 + 34 * math.sin(a)); n = a + 1.57; P = [(220 + 10 * math.cos(n), 128 + 6 * math.sin(n)), t, (220 - 10 * math.cos(n), 128 - 6 * math.sin(n))]; q.peca(P, lambda x, y, a=a: a, tons("folha", (74, 98, 48)), 26, 9, "folha")
    q.nivel(3)
    if q.parte >= 1:
        for (x, y), (dx, dy), c in (((150, 190), (-34, -92), "amarelo"), ((186, 176), (-10, -112), "claro"), ((262, 172), (22, -110), "petroleo"), ((300, 196), (54, -86), "amarelo"), ((338, 236), (66, -50), "claro"), ((112, 236), (-62, -54), "petroleo")): q.alfinete((x, y), (x + dx, y + dy), c, 10, 3.6)
    else: q.pregos([(116, 98), (176, 64), (284, 62), (354, 110), (404, 186), (50, 182)], 2.8)
def policy(q):
    P = [(104, 352), (104, 48), (288, 48), (340, 102), (340, 352)]; q.peca(P, lambda *_: 1.57, luz(["claro", "claro", "cru", "cru"], 200, 200, .001, 1 / 330), 420, 9, "areia", .03); q.nivel(3)
    q.peca([(288, 48), (288, 102), (340, 102)], ate(288, 102), tons("areia", "castanho"), 44, 8, "castanho"); q.nivel(2)
    for k, (a, b, c) in enumerate(((132, 262, "petroleo"), (132, 306, "castanho"), (132, 292, "castanho"), (132, 306, "vermelho"), (132, 270, "castanho"), (132, 206, "castanho"))):
        y = 92 + k * 32; [q.fio((a, y + o), (b, y + o), c, 3) for o in (-3, 0, 3)]; q.pregos([(a, y), (b, y)])
    q.nivel(3)
    for a in (1.15, 1.95): t = (278 + 78 * math.cos(a), 292 + 82 * math.sin(a)); n = a + 1.57; q.peca([(278 + 14 * math.cos(n), 292 + 14 * math.sin(n)), (t[0] + 13 * math.cos(n), t[1] + 13 * math.sin(n)), (t[0] - 13 * math.cos(n), t[1] - 13 * math.sin(n)), (278 - 14 * math.cos(n), 292 - 14 * math.sin(n))], lambda x, y, a=a: a, tons("vermelho", (150, 34, 28)), 50, 8)
    q.nivel(3); N = elipse(278, 288, 48, 48, 0, 30); q.nivel(1)
    for s, c in ((13, (150, 34, 28)), (11, "vermelho"), (9, "vermelho")): [q.fio(N[i], N[(i + s) % 30], c, 2.6) for i in range(30)]
    q.pregos(N); q.cabeca((278, 288), "amarelo", 11)
def hook(q):
    """O anzol inteiro, com a mensagem espetada na ponta: a isca é a conversa."""
    q.linha([(330, 4), (330, 44)], "cru", 4); q.nivel(2)
    e = spline([(330, 74), (330, 180), (326, 270), (280, 352), (196, 366), (128, 318), (112, 250)], False, 14); aço = lambda: q.r.choice([(196, 198, 196), (150, 156, 160), (226, 226, 220), (120, 126, 132)])
    A, B, n = [], [], len(e)
    for i in range(n):
        a, b = e[max(0, i - 1)], e[min(n - 1, i + 1)]; an = math.atan2(b[1] - a[1], b[0] - a[0]) + 1.57; w = 15 * min(1, (n - i) / 16 + .12); A.append((e[i][0] + w * math.cos(an), e[i][1] + w * math.sin(an))); B.append((e[i][0] - w * math.cos(an), e[i][1] - w * math.sin(an)))
    for o in (3, 6, -3, -6, 2, -2):
        for i in range(n):
            if 0 <= i + o < n: q.fio(A[i], B[i + o], aço(), 2)
    q.pregos(A[::2]); q.pregos(B[::2]); q.peca([(110, 236), (124, 292), (160, 300)], ate(110, 236), lambda *_: aço(), 40, 8, (120, 126, 132))
    N = elipse(330, 58, 17, 17, 0, 14); q.linha(N + N[:1], (196, 198, 196), 4); q.pregos(N[::2]); q.nivel(5)
    bal = elipse(136, 160, 116, 78, 0, 54); bal = bal[:7] + [(230, 262)] + bal[11:]
    q.peca(bal, ate(136, 160), luz(["amarelo", "amarelo", (220, 150, 40), (196, 120, 36)], 136, 160, .001, 1 / 180), 380, 9, (170, 100, 30)); q.nivel(3)
    for x in (92, 136, 180): q.cabeca((x, 158), "escuro", 11)
    q.nivel(3); q.linha([(112, 250), (112, 214)], (196, 198, 196), 6); q.prego((112, 212), 3)
def tower(q):
    niveis = [(1, 336), (2, 282), (3, 228), (4, 174), (5, 120), (6, 66)]; cs = ["vermelho", "amarelo", "petroleo", "cru", "vermelho", "amarelo"]
    for (n, y), c in list(zip(niveis, cs))[::-1]:
        inc = (336 - y) * .13
        for i in range(n):
            x = 206 + inc + (i - (n - 1) / 2) * 62; P = [(x - 30, y - 26), (x + 30, y - 26), (x + (-3 if n == 1 else 0), y + 26)]
            q.peca(P, ate(x, y + 60), luz([mistura(c, "claro", .3), c, c, mistura(c, "escuro", .35)], x, y, .004, 1 / 70), 80, 8, mistura(c, "escuro", .3))
        q.nivel(2)
    q.linha([(60, 366), (206, 366), (350, 366)], "castanho", 6); q.pregos([(60, 366), (350, 366)], 3); q.cabeca((203, 364), "claro", 7)
def hours(q):
    C = (220, 204); N = elipse(*C, 158, 158, 0, 72); q.nivel(1)
    for s, c, e in ((25, "petroleo", 1.8), (29, (16, 84, 92), 1.6), (18, "ceu", 1.8)): [q.fio(N[i], N[(i + s) % 72], c, e) for i in range(72)]
    q.pregos(N); q.nivel(2.4); D = elipse(*C, 96, 96, 0, 48)
    q.peca(D, ate(*C), luz(["claro", "claro", "cru", "areia"], 215, 200, .001, 1 / 230), 420, 9, "areia", .02); q.nivel(3)
    for h in range(12): a = h * math.pi / 6; q.cabeca((C[0] + 80 * math.sin(a), C[1] - 80 * math.cos(a)), "vermelho" if h % 3 == 0 else "castanho", 8 if h % 3 == 0 else 5)
    q.nivel(3)
    for a, l, c, e in ((R(38), 66, "escuro", 5), (R(305), 48, "escuro", 6)): [q.fio((C[0] + o, C[1]), (C[0] + l * math.sin(a), C[1] - l * math.cos(a)), c, e) for o in (-4, 0, 4)]
    q.fio((C[0] - 14 * math.sin(R(120)), C[1] + 14 * math.cos(R(120))), (C[0] + 74 * math.sin(R(120)), C[1] - 74 * math.cos(R(120))), "vermelho", 4); q.cabeca(C, "amarelo", 10)
def backup(q):
    def chave(ox, oy, rot, c):
        T = lambda x, y: (ox + x * math.cos(rot) - y * math.sin(rot), oy + x * math.sin(rot) + y * math.cos(rot))
        A = elipse(0, 0, 60, 60, 0, 36); F = [T(*p) for p in elipse(0, 0, 25, 25, 0, 18)]; A2 = [T(*p) for p in A]; c0 = T(0, 0)
        cor = luz([mistura(c, "claro", .4), c, c, mistura(c, "escuro", .35)], *c0, .003, .004)
        H_ = [T(*p) for p in ((54, -14), (246, -14), (246, 14), (228, 14), (228, 50), (206, 50), (206, 30), (190, 30), (190, 56), (166, 56), (166, 14), (54, 14))]
        q.peca(H_, lambda *_: rot, cor, 150, 9, mistura(c, "escuro", .3), .05); q.nivel(2)
        q.peca(A2, lambda x, y: math.atan2(y - c0[1], x - c0[0]) + 1.05, cor, 330, 8, mistura(c, "escuro", .3), .06, furos=[F]); q.contorno(F, mistura(c, "escuro", .3), 8, 1, 2.6); q.pregos(reparte(F, 9)); q.nivel(4)
    chave(338, 112, R(130), "petroleo"); chave(102, 112, R(50), "amarelo")
def net(q):
    C = (220, 200); k = 24; q.nivel(1); aneis = [[(C[0] + r * math.cos(i * 2 * math.pi / k), C[1] + r * .98 * math.sin(i * 2 * math.pi / k)) for i in range(k)] for r in (176, 128, 82, 40)]
    for s, c in ((9, "petroleo"), (7, "ceu")): [q.fio(aneis[0][i], aneis[0][(i + s) % k], c, 2.2) for i in range(k)]
    q.nivel(2)
    for i in range(k):
        for a, b, c in ((0, 1, "vermelho"), (1, 2, "amarelo"), (2, 3, "cru")): q.fio(aneis[a][i], aneis[b][(i + 1) % k], c, 2.8); q.fio(aneis[a][i], aneis[b][(i - 1) % k], c, 2.8)
        q.fio(aneis[0][i], aneis[0][(i + 1) % k], "cru", 4)
    q.nivel(2); [q.pregos(a, 3) for a in aneis]; q.nivel(1)
    for i in range(0, k, 3): q.cabeca(aneis[0][i], ["vermelho", "amarelo", "petroleo", "claro"][i // 3 % 4], 8)
    q.peca([(188, 224), (188, 194), (220, 168), (252, 194), (252, 224)], ate(220, 250), tons("claro", "cru"), 90, 7, "vermelho")
MUNDOS = [pins, tension, four, cushion, policy, hook, tower, hours, backup, net]
def figura(n, estado, S=2):
    q = Parcial({"pregos": 0, "fios": .12, "pronto": 1}[estado], S=S); MUNDOS[n - 1](q); return q
if __name__ == "__main__":
    o = madeira(W * 5, H * 2 + H, 6, 3)
    for n in range(1, 11): im = figura(n, "pronto", 1.5).salvar(None); o.paste(im, ((n - 1) % 5 * W, (n - 1) // 5 * H), im)
    for i, (n, e) in enumerate(((1, "pregos"), (1, "fios"), (6, "pregos"), (6, "fios"), (10, "fios"))): im = figura(n, e, 1.5).salvar(None); o.paste(im, (i * W, 2 * H), im)
    o.save("/tmp/arte/mundos.png")
