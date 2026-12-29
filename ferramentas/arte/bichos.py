"""Hedgehog.risk: os bichos em fio e alfinete.
Hedgehog: ouriço-europeu (Erinaceus europaeus). Dona Zilá: suindara (Tyto furcata). Nico: caxinguelê (Guerlinguetus brasiliensis)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fio import *
CAB = ["vermelho", "amarelo", "petroleo", "claro", "vermelho", "petroleo", "amarelo"]
ate = lambda fx, fy: (lambda x, y: math.atan2(y - fy, x - fx))
def tons(*cs):
    return lambda x, y, r: r.choice(cs)
def luz(cs, cx, cy, ex, ey, ruido=.22):
    """Do claro (perto da luz) ao escuro: escolhe na lista de tons pela posição."""
    def f(x, y, r):
        t = ((x - cx) * ex + (y - cy) * ey) + .5 + r.gauss(0, ruido); return cs[min(len(cs) - 1, max(0, int(t * len(cs))))]
    return f

def ouriço(humor="normal", S=2, bola=False):
    q = Quadro(900, 700, S, 11, 1.8); r = q.r
    # corpo: um domo; a cabeça sai à direita
    corpo = spline([(92, 470), (112, 330), (200, 218), (330, 165), (460, 176), (560, 236), (612, 322), (618, 420), (560, 520), (420, 560), (240, 560), (130, 535)])
    # pés de trás, mais escuros
    for pe in ([(188, 540), (240, 530), (262, 572), (250, 604), (196, 610), (172, 592)], [(520, 530), (566, 524), (584, 570), (578, 602), (524, 608), (506, 588)]):
        P = spline(pe); N = q.encher(P, lambda x, y: 1.5, tons("marrom", "escuro", "castanho"), 90, 8, jit=.2); q.pregos(N, 2, 2)
    q.nivel(3)
    barriga = spline([(130, 500), (260, 470), (420, 462), (560, 440), (610, 470), (560, 552), (420, 584), (250, 584), (150, 556)])
    N = q.encher(barriga, lambda x, y: math.pi / 2 + (x - 380) / 900, luz(["areia", "castanho", "castanho", "marrom"], 380, 530, 0, 1 / 120), 420, 9); q.pregos(N, 2.2, 2)
    q.nivel(3)
    # manto de fios por baixo dos alfinetes
    N = q.encher(corpo, ate(640, 470), luz(["castanho", "marrom", "marrom", "escuro"], 330, 340, -.0006, 1 / 420), 700, 10, jit=.1); q.nivel(3)
    # espinhos: alfinetes em fileiras, de trás para a frente, abrindo em leque
    fil = []
    for k in range(9):
        t = k / 8; esc = 1 - t * .84; cx, cy = 372 + t * 150, 486 - t * 26
        n = int(34 - k * 2.6)
        for i in range(n):
            a = math.radians(176 + (176 + 40 - 40) * 0 + (i + (k % 2) * .5 + r.uniform(-.2, .2)) / n * 172)
            rx, ry = 292 * esc + 10, 322 * esc + 6; b = (cx + rx * .8 * math.cos(a), cy + ry * .8 * math.sin(a)); comp = 74 - 16 * t + r.uniform(-9, 9)
            ang = a - .30 * (1 - t) - .12; fil.append((k, b, (b[0] + comp * math.cos(ang), b[1] + comp * math.sin(ang)), CAB[(i * 3 + k * 2 + r.randrange(2)) % 7], 7.6 - t * 1.5))
    ult = 0
    for k, b, p, c, rr in fil:
        if p[0] > 612 and p[1] > 300: continue
        if k != ult: q.nivel(2.6); ult = k
        q.alfinete(b, p, c, rr, 2.7)
    q.nivel(4)
    # cabeça: focinho fino, orelha pequena, máscara clara
    dy = 6 if humor == "preocupa" else 0
    tufo = spline([(520, 300), (566, 276), (612, 286), (640, 330), (642, 420), (616, 500), (560, 536), (522, 500), (512, 400)])
    N = q.encher(tufo, ate(760, 440 + dy), luz(["claro", "areia", "areia", "castanho"], 590, 400, 0, 1 / 300), 330, 9, jit=.1); q.pregos(N, 2.2, 2)
    q.nivel(3)
    rosto = spline([(566, 338), (616, 318), (668, 336), (716, 374), (770, 412 + dy), (812, 428 + dy), (828, 446 + dy), (812, 466 + dy), (760, 482 + dy), (700, 500), (640, 512), (588, 492), (560, 430)])
    N = q.encher(rosto, ate(822, 446 + dy), luz(["claro", "cru", "areia", "castanho"], 690, 410, .0009, 1 / 190, .2), 460, 8, jit=.05); q.pregos(N, 2, 2)
    # faixa escura que passa pelo olho até o nariz, como no ouriço de verdade
    faixa = spline([(640, 372), (676, 362), (722, 392), (778, 424 + dy), (812, 438 + dy), (780, 446 + dy), (722, 432 + dy), (670, 416), (644, 400)])
    q.nivel(1.6); q.encher(faixa, ate(820, 442 + dy), tons("marrom", "castanho", "marrom"), 90, 8, jit=.05)
    q.nivel(2.4)
    orelha = spline([(560, 330), (566, 290), (594, 268), (626, 282), (634, 318), (610, 346), (578, 350)]); N = q.encher(orelha, ate(604, 372), tons("castanho", "marrom", "areia"), 150, 7); q.pregos(N, 2, 2)
    dentro = spline([(578, 324), (584, 300), (600, 288), (616, 300), (618, 322), (600, 336)]); q.nivel(1.4); q.encher(dentro, ate(602, 350), tons((214, 138, 112), (190, 108, 88)), 50, 7)
    q.nivel(3)
    # olho e nariz: cabeças de alfinete pretas
    if humor == "feliz": N = [(688 + 19 * math.cos(a), 402 + 15 * math.sin(a)) for a in np.linspace(math.pi * 1.04, math.pi * 1.96, 7)]; q.linha(N, (16, 11, 9), 6); q.pregos(N[::6], 2.2)
    else: q.cabeca((690, 396), (30, 21, 18), 16.5)
    if humor == "preocupa": q.linha([(664, 366), (690, 358), (712, 364)], "escuro", 4)
    q.cabeca((828, 444 + dy), (34, 24, 22), 13.5)
    bo = {"feliz": [(794, 470), (770, 490), (736, 490), (716, 476)], "normal": [(796, 472), (768, 483), (738, 480)], "preocupa": [(794, 484), (770, 482), (748, 492)]}[humor]; q.linha(bo, "escuro", 3.4); q.prego(bo[-1], 2)
    for a, l in ((.1, 76), (-.12, 70), (.32, 64)): q.fio((786, 460 + dy), (786 + l * math.cos(a) * .9, 460 + dy + l * math.sin(a)), "claro", 1)
    # patas da frente
    for pe in ([(596, 470), (652, 470), (676, 540), (700, 590), (682, 606), (628, 606), (608, 566)], [(326, 520), (388, 512), (410, 580), (420, 604), (396, 616), (340, 614), (322, 586)]):
        P = spline(pe); N = q.encher(P, lambda x, y: 1.4, luz(["areia", "castanho", "marrom"], pe[0][0] + 30, 560, 0, 1 / 100), 120, 7, jit=.2); q.pregos(N, 2, 2)
        fx, fy = pe[3]
        for j in range(4): q.fio((fx - 8 - j * 14, fy - 2), (fx + 6 - j * 14, fy + 14), "claro", 3)
    q.nivel(5)
    # alça e novelo a tiracolo
    al = spline([(560, 236), (528, 340), (486, 440), (462, 486)], False, 8)
    for o in (-5, 0, 5): q.linha([(x + o, y) for x, y in al[::4]], "cru", 4.4)
    novelo(q, 452, 520, 62, "vermelho")
    return q
def bola(S=2):
    """Quase fechado: a bola de alfinetes, com o focinho de fora para espiar."""
    q = Quadro(700, 640, S, 17, 1.8); r = q.r; cx, cy = 350, 326
    q.encher(elipse(cx, cy, 200, 196), ate(cx, cy), luz(["castanho", "marrom", "escuro"], cx, cy, 0, 1 / 460), 500, 11); q.nivel(3)
    for k in range(9):
        R0 = 214 - k * 23; n = int(46 - k * 4.6)
        for i in range(n):
            a = (i + (k % 2) * .5 + r.uniform(-.2, .2)) / n * 6.283; L = 66 - k * 2 + r.uniform(-8, 8); b = (cx + R0 * .84 * math.cos(a), cy + R0 * .84 * math.sin(a)); an = a + .22
            if k > 3 and b[0] > 390 and b[1] > 330: continue
            q.alfinete(b, (b[0] + L * math.cos(an), b[1] + L * math.sin(an)), CAB[(i * 3 + k * 2 + r.randrange(2)) % 7], 7.4 - k * .15, 2.7)
        q.nivel(2.4)
    F = spline([(388, 372), (430, 330), (492, 338), (540, 386), (560, 424), (548, 446), (500, 456), (430, 462), (388, 430)]); N = q.encher(F, ate(560, 432), luz(["claro", "cru", "areia", "castanho"], 460, 396, 0, 1 / 130), 260, 7, jit=.05); q.pregos(N, 2, 2); q.nivel(2)
    q.encher(spline([(452, 366), (490, 366), (548, 418), (520, 426), (462, 398)]), ate(556, 428), tons("marrom", "castanho"), 60, 7, jit=.05); q.nivel(2); q.cabeca((484, 384), (30, 21, 18), 14); q.linha([(462, 358), (486, 350), (506, 358)], "escuro", 4); q.cabeca((558, 430), (34, 24, 22), 11); q.linha([(530, 456), (508, 452), (490, 460)], "escuro", 3)
    for x in (404, 452):
        P = spline([(x - 18, 452), (x + 20, 448), (x + 26, 480), (x + 14, 496), (x - 14, 494), (x - 24, 476)]); N = q.encher(P, lambda *_: 1.4, tons("areia", "castanho"), 70, 7); q.pregos(N, 2, 2)
        for j in range(3): q.fio((x - 8 + j * 11, 490), (x - 6 + j * 12, 504), "claro", 3)
    return q
def novelo(q, x, y, R, cor):
    q.nivel(4); E = [mistura(cor, "escuro", .45), rgb(cor), rgb(cor), mistura(cor, "claro", .28)]
    circ = elipse(x, y, R, R, 0, 90)
    q.encher(circ, lambda *_: .3, E[0], 90, 5, jit=.05, esp=4.4)
    for ang, n in ((.9, 26), (-.55, 26), (2.05, 22), (.2, 15)):
        for i in range(n):
            o = (i / (n - 1) - .5) * 1.5 * R * (.95 if n > 20 else .55); half = math.sqrt(max(0, R * R - o * o)) * (.98 if n > 20 else .92); c, s = math.cos(ang), math.sin(ang); m = (x - s * o, y + c * o)
            lum = (-(m[0] - x) - (m[1] - y)) / R; q.fio((m[0] - c * half, m[1] - s * half), (m[0] + c * half, m[1] + s * half), E[2] if lum > -.3 else E[0] if q.r.random() < .5 else E[1], 3.6, .08) if lum < .4 else q.fio((m[0] - c * half, m[1] - s * half), (m[0] + c * half, m[1] + s * half), E[3], 3.6)

def zila(humor="normal", S=2):
    """Suindara: disco em coração, olhos escuros, manto dourado, peito claro pintadinho, pernas compridas."""
    q = Quadro(560, 820, S, 5, 1.8)
    for x0 in (236, 322):  # pernas e garras no poleiro
        P = spline([(x0 - 20, 628), (x0 + 22, 628), (x0 + 14, 740), (x0 - 12, 740)]); q.encher(P, lambda *_: 1.57, tons("cru", "claro", "areia"), 90, 7, jit=.06)
    q.nivel(4)
    N = [(60, 756), (500, 744), (504, 772), (62, 786)]; q.encher(N, lambda *_: -.03, luz(["castanho", "marrom", "escuro"], 280, 765, 0, 1 / 30), 90, 9, jit=.03, esp=3); q.nivel(4)
    for x0 in (236, 322):
        for j in (-22, -2, 18): q.linha([(x0 + 2, 736), (x0 + j, 754), (x0 + j * 1.25, 778)], (214, 190, 160), 7); q.prego((x0 + j * 1.25, 780), 2.6)
    cauda = spline([(214, 600), (350, 600), (338, 700), (318, 726), (246, 728), (226, 700)]); q.nivel(3); q.encher(cauda, lambda *_: 1.57, luz(["areia", "castanho", "castanho"], 280, 660, 0, 1 / 130), 170, 8, jit=.04)
    q.nivel(3)
    corpo = spline([(280, 300), (370, 326), (422, 420), (410, 540), (350, 630), (280, 662), (212, 632), (150, 540), (138, 420), (190, 326)])
    N = q.encher(corpo, lambda x, y: math.pi / 2 + (x - 280) / 520, luz(["claro", "claro", "cru", "areia"], 262, 470, .0016, 1 / 460), 700, 9, jit=.12); q.pregos(N, 2.2, 2)
    q.nivel(1.6)
    for i in range(7):  # as pintas em gota são alfinetinhos, em fileiras desencontradas
        for j in range(4 + i % 2):
            x, y = 280 + (j - (3 + i % 2) / 2) * 38 + q.r.uniform(-6, 6), 408 + i * 32 + q.r.uniform(-5, 5)
            if ((x - 280) / 100) ** 2 + ((y - 490) / 128) ** 2 < 1 and y > 486: q.cabeca((x, y), "marrom", 3.4)
    q.nivel(5)
    for s in (-1, 1):  # asas: leques de retas do ombro às pontas
        f = lambda x: 280 + s * x
        A = spline([(f(74), 316), (f(136), 336), (f(178), 420), (f(184), 530), (f(156), 636), (f(112), 712), (f(98), 650), (f(112), 540), (f(104), 420)])
        N = q.encher(A, ate(f(96), 250), luz(["amarelo", (214, 150, 66), "castanho", "castanho", "marrom"], f(140), 500, 0, 1 / 420, .16), 520, 9, jit=.05); q.pregos(N, 2.2, 2); q.nivel(1.6)
        MA = q.mascara(elipse(f(142), 505, 30, 150, -s * .06)); [q.cabeca((f(120 + (j % 3) * 22 + (j // 3 % 2) * 9), 366 + j * 10.5), "claro" if j % 2 else "escuro", 2.9) for j in range(28) if MA[int(366 + j * 10.5), int(f(120 + (j % 3) * 22 + (j // 3 % 2) * 9))]]
        q.nivel(4)
    cab = spline([(280, 92), (372, 108), (432, 178), (436, 262), (386, 342), (280, 382), (174, 342), (124, 262), (128, 178), (188, 108)])
    N = q.encher(cab, ate(280, 250), luz(["amarelo", (218, 158, 76), "castanho", "castanho"], 280, 200, 0, 1 / 330), 420, 9, jit=.05); q.pregos(N, 2.2); q.nivel(3.6)
    # disco facial em coração: raios que saem de cada olho
    for s in (-1, 1):
        f = lambda x: 280 + s * x
        D = spline([(f(0), 172), (f(40), 134), (f(92), 136), (f(130), 184), (f(130), 250), (f(92), 316), (f(36), 358), (f(0), 372)])
        N = q.encher(D, ate(f(62), 236), luz(["claro", "claro", "cru", (226, 200, 170)], f(62), 236, s * .0012, .0016), 420, 8, jit=.03); q.contorno(D, "castanho", 8, 1, 2.6); q.pregos(N, 2.2)
    q.nivel(3)
    V = spline([(268, 180), (292, 180), (300, 262), (292, 318), (268, 318), (260, 262)]); q.encher(V, lambda *_: 1.57, tons("claro", "cru"), 60, 7, jit=.05); q.nivel(2.5)
    for s in (-1, 1):
        x = 280 + s * 62
        q.encher(elipse(x, 238, 34, 36), ate(x, 238), tons("areia", "castanho", (200, 150, 110)), 90, 6, jit=.05); q.nivel(2)
        if humor == "feliz": N = [(x + 25 * math.cos(a), 246 + 20 * math.sin(a)) for a in np.linspace(math.pi * 1.04, math.pi * 1.96, 7)]; q.linha(N, (20, 13, 10), 7)
        else: q.cabeca((x, 238), (32, 20, 16), 24)
        if humor == "preocupa": q.linha([(x - s * 24, 188), (x + s * 26, 200)], "castanho", 5)
    q.nivel(3); B = spline([(268, 284), (292, 284), (294, 312), (281, 340), (268, 312)]); q.encher(B, lambda *_: 1.57, tons((228, 186, 150), (206, 150, 116)), 46, 5, jit=.04, esp=2.4)
    # óculos de arame pendurados num fio: aposentada, lê tudo antes de assinar
    q.nivel(4)
    for s in (-1, 1): E = elipse(280 + s * 34, 452, 27, 22, 0, 30); q.linha(E + E[:1], "amarelo", 4)
    q.linha([(273, 450), (287, 450)], "amarelo", 4)
    for s in (-1, 1): q.linha([(280 + s * 61, 450), (280 + s * 92, 400), (280 + s * 100, 366)], "vermelho", 2.6)
    return q

def nico(humor="normal", S=2, chave=True):
    """Caxinguelê: esquilo pequeno, pelo ferrugem e oliva, anel claro no olho, cauda fina e comprida."""
    q = Quadro(640, 760, S, 9, 1.8); FE = (190, 104, 48); OL = (122, 92, 46)
    # cauda em S: leque de fios dos dois lados de um eixo
    eixo = spline([(256, 640), (150, 640), (76, 560), (66, 440), (112, 330), (180, 262), (190, 180), (140, 128)], False, 26); m = len(eixo)
    for camada, (cs, esc) in enumerate((((mistura(FE, "claro", .45), "areia"), 1), ((FE, OL, "ferrugem"), .82), (("marrom", OL, "marrom"), .5))):
        for i in range(2, m - 1):
            (x0, y0), (x1, y1) = eixo[i - 1], eixo[i + 1]; a = math.atan2(y1 - y0, x1 - x0); lar = 54 * esc * math.sin(math.pi * min(1, .16 + i / m * .92)) ** .55
            for s in (-1, 1):
                for _ in range(2): b = a + s * (.95 + q.r.uniform(-.14, .14)); L = lar * q.r.uniform(.8, 1.08); q.fio(eixo[i], (eixo[i][0] + L * math.cos(b) * 1.25, eixo[i][1] + L * math.sin(b) * 1.25), q.r.choice(cs), 2)
        q.nivel(2)
    q.pregos(eixo[4:-12], 2.2, 5); q.nivel(4)
    coxa2 = spline([(330, 560), (420, 560), (452, 640), (420, 690), (320, 690)]); q.encher(coxa2, lambda *_: 1.2, tons(OL, "marrom"), 130, 9); q.nivel(3)
    corpo = spline([(330, 300), (396, 318), (436, 392), (452, 500), (440, 610), (380, 680), (290, 690), (226, 640), (216, 530), (244, 410), (286, 326)])
    N = q.encher(corpo, lambda x, y: math.pi / 2 + (x - 330) / 420, luz([mistura(FE, "amarelo", .3), FE, OL, "marrom"], 340, 480, -.0032, .0006, .16), 640, 9, jit=.13); q.pregos(N, 2.2, 2); q.nivel(2.4)
    bar = spline([(384, 366), (424, 420), (438, 520), (424, 610), (378, 646), (350, 580), (352, 470)]); q.encher(bar, lambda x, y: 1.5, luz(["claro", (240, 196, 140), (224, 160, 96)], 395, 500, .003, .001), 240, 8, jit=.1); q.nivel(4)
    coxa = spline([(262, 520), (340, 510), (396, 566), (398, 640), (350, 690), (262, 694), (214, 640), (220, 566)]); N = q.encher(coxa, ate(372, 690), luz([FE, "ferrugem", OL, "marrom"], 300, 600, 0, 1 / 240), 340, 9, jit=.08); q.pregos(N, 2.2, 2); q.nivel(3)
    pe = spline([(300, 676), (400, 672), (470, 690), (482, 708), (440, 716), (310, 716)]); N = q.encher(pe, lambda *_: .05, tons("ferrugem", "castanho", FE), 90, 8, jit=.08)
    for j in range(4): q.fio((462 + j * 4, 694 + j * 6), (494 - j * 3, 702 + j * 6), "escuro", 3.4)
    q.nivel(4)
    # cabeça
    for ox, k in ((372, 0), (322, 1)):
        O = spline([(ox - 26, 176), (ox - 22, 128), (ox + 2, 104), (ox + 26, 126), (ox + 28, 178)]); q.encher(O, ate(ox, 220), tons("ferrugem", FE, "castanho"), 110, 7); q.nivel(1.5)
        O = spline([(ox - 12, 172), (ox - 10, 138), (ox + 2, 124), (ox + 14, 138), (ox + 14, 174)]); q.encher(O, ate(ox, 220), tons((226, 170, 130), (206, 140, 104)), 44, 7); q.nivel(3)
    cab = spline([(290, 196), (344, 156), (410, 164), (458, 206), (500, 250), (516, 280), (500, 306), (446, 328), (380, 342), (316, 326), (278, 270)])
    N = q.encher(cab, ate(520, 284), luz([mistura(FE, "amarelo", .25), FE, "ferrugem", OL], 390, 240, -.0008, 1 / 230, .18), 460, 8, jit=.06); q.pregos(N, 2.2, 2); q.nivel(2)
    boc = spline([(430, 270), (480, 258), (514, 282), (498, 308), (440, 326), (396, 330), (404, 296)]); q.encher(boc, ate(516, 282), tons("claro", "cru", (240, 206, 156)), 130, 7, jit=.05); q.nivel(1.8)
    anel = elipse(414, 232, 33, 28, .2); q.encher(anel, ate(414, 232), tons("claro", "cru"), 90, 6, jit=.04); q.nivel(2)
    if humor == "feliz": q.linha([(414 + 20 * math.cos(a), 238 + 16 * math.sin(a)) for a in np.linspace(math.pi * 1.04, math.pi * 1.96, 7)], (20, 13, 10), 6.5)
    else: q.cabeca((415, 232), (30, 19, 15), 19)
    if humor == "preocupa": q.linha([(388, 188), (414, 180), (438, 190)], "marrom", 4.5)
    q.cabeca((512, 276), (52, 34, 30), 9)
    q.linha({"feliz": [(498, 298), (476, 314), (448, 310)], "normal": [(498, 298), (474, 306), (452, 303)], "preocupa": [(496, 304), (474, 302), (454, 312)]}[humor], "escuro", 3)
    for a in (-.1, .12, .34): q.fio((484, 290), (484 + 74 * math.cos(a), 290 + 74 * math.sin(a)), "claro", 1)
    q.nivel(5)
    # braço com a chave de boca
    ch = [(520, 330), (536, 326), (520, 520), (504, 520)]; chave and q.encher(ch, lambda *_: 1.65, tons((176, 178, 178), (136, 140, 142), (212, 212, 208)), 40, 6, jit=.02, esp=3)
    for cy, s in ((322, -1), (530, 1)) if chave else ():
        E = [(520 + 30 * math.cos(a), cy + 28 * math.sin(a)) for a in np.linspace(-math.pi / 2 * s + .75, -math.pi / 2 * s + 2 * math.pi - .75, 18)]
        for w in (0, 5, 10): q.linha([(520 + (x - 520) * (1 - w / 34), cy + (y - cy) * (1 - w / 34)) for x, y in E], (188, 190, 188) if w != 5 else (146, 150, 152), 5.4)
    q.nivel(4)
    br = spline([(352, 372), (392, 376), (432, 418), (490, 420), (528, 412), (538, 436), (510, 458), (440, 466), (376, 440)]); N = q.encher(br, lambda x, y: .15 if x > 420 else .9, luz([FE, "ferrugem", OL], 430, 420, 0, 1 / 110), 190, 8, jit=.12); q.pregos(N, 2, 2)
    for j in range(4): q.linha([(520, 410 + j * 13), (546, 412 + j * 13)], "ferrugem", 8)
    return q
FEITOS = {"bola": bola, "hedgehog": ouriço, "zila": zila, "nico": nico}
if __name__ == "__main__":
    for n in (sys.argv[1:] or FEITOS): q = FEITOS[n](S=2); q.salvar(f"/tmp/arte/{n}.png", q.w, madeira(q.w, q.h, 5, 3, luz=.3))
