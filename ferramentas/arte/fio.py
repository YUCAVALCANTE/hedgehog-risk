"""Hedgehog.risk: o material. Madeira escura, pregos de aço, alfinetes de cabeça colorida e fio de algodão esticado.
Tudo aqui é reta: as curvas aparecem porque muitas retas se cruzam entre pregos do contorno."""
import math, random
import cairo, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates

COR = {"cru": (238, 222, 190), "vermelho": (196, 48, 38), "petroleo": (24, 112, 122), "amarelo": (238, 176, 40), "marrom": (92, 58, 36),
       "castanho": (142, 92, 54), "escuro": (46, 32, 26), "claro": (250, 241, 220), "areia": (206, 170, 120), "ceu": (110, 176, 182), "folha": (104, 128, 62), "ferrugem": (170, 84, 40), "cinza": (150, 142, 132)}
def rgb(c): return COR[c] if isinstance(c, str) else c
def mistura(a, b, t):
    a, b = rgb(a), rgb(b); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def spline(pts, fechada=True, n=14):
    """Curva suave que passa pelos pontos (Catmull-Rom)."""
    P = [np.array(p, float) for p in pts]; out = []; m = len(P)
    for i in range(m if fechada else m - 1):
        g = (lambda k: P[k % m]) if fechada else (lambda k: P[min(max(k, 0), m - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    if not fechada: out.append(tuple(P[-1]))
    return out
def elipse(cx, cy, rx, ry, rot=0, n=60, a0=0, a1=2 * math.pi):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c) for a in (a0 + (a1 - a0) * i / n for i in range(n))]
def reparte(pts, passo, fechada=True):
    """Pregos a cada `passo` ao longo do contorno."""
    P = list(pts) + ([pts[0]] if fechada else []); L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    n = max(3, round(L[-1] / passo)); out = []; j = 0
    for k in range(n + (0 if fechada else 1)):
        d = L[-1] * k / n
        while j < len(L) - 2 and L[j + 1] < d: j += 1
        t = (d - L[j]) / max(1e-9, L[j + 1] - L[j]); out.append((P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t))
    return out

class Quadro:
    """Uma camada de fios e pregos. S = quantos pixels por unidade (desenha grande e reduz)."""
    def __init__(self, w, h, S=2, semente=7, esp=1.7):
        self.w, self.h, self.S, self.esp = w, h, S, esp; self.r = random.Random(semente)
        self.camadas = []; self._nova()
    def _nova(self):
        self.sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(self.w * self.S), int(self.h * self.S)); self.c = cairo.Context(self.sup); self.c.scale(self.S, self.S); self.c.set_line_cap(cairo.LINE_CAP_ROUND)
    def nivel(self, alto=3.2):
        """Fecha o andar atual: o que vier depois fica por cima e faz sombra nele."""
        self.camadas.append((self._img(), alto)); self._nova()
    def _img(self):
        a = np.ndarray((self.sup.get_height(), self.sup.get_width(), 4), np.uint8, self.sup.get_data()).astype(np.float32) / 255
        return a[..., [2, 1, 0, 3]].copy()  # pré-multiplicada
    # ---- fio: corpo, aresta de luz e a torção do algodão
    def fio(self, p, q, cor, esp=None, var=.1, alfa=1):
        e = esp or self.esp; c = self.c; k = 1 + self.r.uniform(-var, var); R = [min(1, v / 255 * k) for v in rgb(cor)]
        dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy)
        if d < 1: return
        nx, ny = -dy / d, dx / d
        if ny > 0: nx, ny = -nx, -ny
        c.move_to(*p); c.line_to(*q); c.set_line_width(e * 1.25); c.set_source_rgba(R[0] * .42, R[1] * .4, R[2] * .42, .9 * alfa); c.stroke()
        c.move_to(*p); c.line_to(*q); c.set_line_width(e * .86); c.set_source_rgba(*R, alfa); c.stroke()
        o = e * .2; c.move_to(p[0] + nx * o, p[1] + ny * o); c.line_to(q[0] + nx * o, q[1] + ny * o); c.set_line_width(e * .3); c.set_source_rgba(*[min(1, v * .72 + .32) for v in R], .75 * alfa)
        c.set_dash([e * 1.5, e * .95], self.r.uniform(0, 4)); c.stroke(); c.set_dash([])
    def linha(self, pts, cor, esp=None):
        for a, b in zip(pts, pts[1:]): self.fio(a, b, cor, esp)
    def mascara(self, poly):
        s = cairo.ImageSurface(cairo.FORMAT_A8, int(self.w), int(self.h)); c = cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_NONE)
        c.move_to(*poly[0]); [c.line_to(*p) for p in poly[1:]]; c.close_path(); c.set_source_rgba(1, 1, 1, 1); c.fill(); s.flush()
        return np.ndarray((s.get_height(), s.get_stride()), np.uint8, s.get_data())[:, :int(self.w)] > 0
    def encher(self, poly, direcao, cor, n, passo=11, pula=0, jit=.12, esp=None, maxl=1e9, furos=(), pregos=None):
        """Preenche a figura com n fios de prego a prego. direcao(x, y) = ângulo; cor(x, y, r) = cor do fio que passa ali."""
        M = self.mascara(poly).copy()
        for f in furos: M &= ~self.mascara(f)
        N = np.array(pregos if pregos is not None else reparte(poly, passo)); ys, xs = np.nonzero(M)
        if not len(xs): return N
        H, W = M.shape; feito = {}; tent = 0
        while len(feito) < n and tent < n * 6:
            tent += 1; k = self.r.randrange(len(xs)); x, y = float(xs[k]), float(ys[k]); a = direcao(x, y) + self.r.gauss(0, jit); ux, uy = math.cos(a), math.sin(a); pontas = []
            for s in (1, -1):
                t = 0
                while t < maxl:
                    t += 3; X, Y = int(x + s * ux * t), int(y + s * uy * t)
                    if not (0 <= X < W and 0 <= Y < H) or not M[Y, X]: break
                pontas.append((x + s * ux * t, y + s * uy * t, t < maxl))
            I = [int(np.argmin((N[:, 0] - p[0]) ** 2 + (N[:, 1] - p[1]) ** 2)) for p in pontas]; ch = tuple(sorted(I))
            if I[0] == I[1] or feito.get(ch, 0) > pula: tent += 0; continue
            A, B = [tuple(N[I[j]]) if math.dist(N[I[j]], pontas[j][:2]) < passo * 1.6 or pontas[j][2] else pontas[j][:2] for j in (0, 1)]
            m = [M[min(H - 1, max(0, int(A[1] + (B[1] - A[1]) * t))), min(W - 1, max(0, int(A[0] + (B[0] - A[0]) * t)))] for t in (.2, .35, .5, .65, .8)]
            if sum(m) < 4: continue
            feito[ch] = feito.get(ch, 0) + 1; self.fio(A, B, cor(x, y, self.r) if callable(cor) else cor, esp)
        return N
    def contorno(self, poly, cor, passo=11, voltas=2, esp=None, fechada=True):
        N = reparte(poly, passo, fechada)
        for v in range(voltas):
            k = 1 + v
            for i in range(0, len(N) - (0 if fechada else k)): self.fio(N[i], N[(i + k) % len(N)], cor, esp)
        return N
    def envelope(self, A, B, cor, esp=None):
        """Curva de retas: liga o prego i de um lado ao prego i do outro."""
        for i in range(min(len(A), len(B))): self.fio(A[i], B[i], cor(i) if callable(cor) else cor, esp)
    # ---- metal
    def prego(self, p, r=2.6):
        x, y = p; c = self.c
        c.arc(x + r * .25, y + r * .35, r * 1.1, 0, 7); c.set_source_rgba(.05, .03, .02, .6); c.fill()
        g = cairo.RadialGradient(x - r * .4, y - r * .5, r * .1, x, y, r); g.add_color_stop_rgb(0, 1, .99, .95); g.add_color_stop_rgb(.35, .8, .78, .74); g.add_color_stop_rgb(1, .33, .31, .3)
        c.arc(x, y, r, 0, 7); c.set_source(g); c.fill()
    def pregos(self, N, r=2.6, salta=1):
        for p in list(N)[::salta]: self.prego(p, r)
    def cabeca(self, p, cor, r=8):
        x, y = p; c = self.c; R = [v / 255 for v in rgb(cor)]
        c.arc(x + r * .3, y + r * .42, r * 1.05, 0, 7); c.set_source_rgba(.05, .03, .02, .38); c.fill()
        g = cairo.RadialGradient(x - r * .38, y - r * .42, r * .08, x + r * .1, y + r * .1, r * 1.15)
        g.add_color_stop_rgb(0, *[min(1, v * .5 + .55) for v in R]); g.add_color_stop_rgb(.35, *R); g.add_color_stop_rgb(1, *[v * .4 for v in R])
        c.arc(x, y, r, 0, 7); c.set_source(g); c.fill()
        c.save(); c.translate(x - r * .36, y - r * .42); c.rotate(-.7); c.scale(1, .55); c.arc(0, 0, r * .24, 0, 7); c.restore(); c.set_source_rgba(1, 1, 1, .9); c.fill()
        c.arc(x, y, r * .82, .5, 1.5); c.set_line_width(r * .1); c.set_source_rgba(1, 1, 1, .22); c.stroke()
    def alfinete(self, p, q, cor, r=7, esp=2.4):
        """Da pele (p) até a cabeça colorida (q): haste de aço que afina na ponta."""
        c = self.c; dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy); nx, ny = -dy / d, dx / d
        for f, col in ((1.35, (.16, .13, .12)), (1, (.62, .6, .57))):
            e = esp * f / 2; c.move_to(p[0] + nx * e * .35, p[1] + ny * e * .35); c.line_to(q[0] + nx * e, q[1] + ny * e); c.line_to(q[0] - nx * e, q[1] - ny * e); c.line_to(p[0] - nx * e * .35, p[1] - ny * e * .35); c.close_path(); c.set_source_rgb(*col); c.fill()
        s = -1 if ny > 0 else 1; c.move_to(*p); c.line_to(q[0] + s * nx * esp * .2, q[1] + s * ny * esp * .2); c.set_line_width(esp * .34); c.set_source_rgba(1, 1, 1, .85); c.stroke()
        self.cabeca(q, cor, r)
    # ---- saída
    def juntar(self, sombra=.62):
        """Empilha os andares, cada um com a sua sombra. Devolve RGBA pré-multiplicada."""
        self.nivel(); S = self.S; out = np.zeros_like(self.camadas[0][0])
        for im, alto in self.camadas:
            d = max(1, int(alto * S)); a = im[..., 3]
            sh = np.zeros_like(a); sh[d:, int(d * .7):] = a[:-d, :a.shape[1] - int(d * .7)]
            sh = np.clip(gaussian_filter(sh, S * alto * .42) * .9 + gaussian_filter(sh, S * alto * 1.6) * .35, 0, 1) * sombra
            cor = np.array([.055, .03, .015], np.float32)
            out[..., :3] = out[..., :3] * (1 - sh[..., None]) + cor * sh[..., None]; out[..., 3] = out[..., 3] * (1 - sh) + sh
            out = im + out * (1 - a[..., None])
        self.camadas = []; return out
    def salvar(self, arq, larg=None, fundo=None, q=88):
        im = para_pil(self.juntar()); L = larg or self.w; im = im.resize((int(L), round(L * self.h / self.w)), Image.LANCZOS)
        if fundo is not None: b = fundo.convert("RGBA").resize(im.size, Image.LANCZOS); b.alpha_composite(im); im = b.convert("RGB")
        if arq: im.save(arq, quality=q, method=6) if str(arq).endswith("webp") else im.save(arq)
        return im
def para_pil(a):
    al = np.clip(a[..., 3:4], 1e-6, 1); return Image.fromarray((np.clip(np.concatenate([a[..., :3] / al, a[..., 3:4]], -1), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")

def ruido(h, w, ey, ex, r, repete=True):
    n = r.standard_normal((h, w)).astype(np.float32); n = gaussian_filter(n, (ey, ex), mode="wrap" if repete else "reflect"); return n / n.std()
def madeira(w, h, tabuas=4, semente=3, tom=(74, 47, 31), vertical=False, luz=0):
    """Tábuas escuras com veio, poros e juntas. Repete nas bordas quando tabuas é inteiro."""
    if vertical: return madeira(h, w, tabuas, semente, tom, False, luz).transpose(Image.TRANSPOSE)
    r = np.random.default_rng(semente); y, x = np.mgrid[0:h, 0:w].astype(np.float32); th = h / tabuas; out = np.zeros((h, w, 3), np.float32); base = np.array(tom, np.float32)
    for k in range(tabuas):
        a, b = int(k * th), int((k + 1) * th); hh = b - a; on = ruido(hh, w, 26, 230, r) * 9; Y = y[a:b] - a + on
        an = .5 + .5 * np.sin((Y + 40 * np.sin((Y + 60) / 47)) / (3.4 + r.random() * 1.8)); fib = ruido(hh, w, .7, 34, r); por = (ruido(hh, w, .55, 9, r) > 2.1).astype(np.float32); lar = ruido(hh, w, 30, 160, r)
        v = 1 + (an - .5) * .2 + fib * .055 + lar * .05 - gaussian_filter(por, (.4, 1.2)) * .38 + r.uniform(-.1, .1)
        d = np.minimum(y[a:b] - a, b - 1 - y[a:b]); v *= 1 - .72 * np.exp(-(d / 1.6) ** 2) - .16 * np.exp(-d / 9); v += .16 * np.exp(-((y[a:b] - a - 4) / 1.8) ** 2)
        col = base * np.array([1 + r.uniform(-.03, .03), 1, 1 + r.uniform(-.04, .04)]); out[a:b] = col * v[..., None]
    if luz: out *= (1 + luz * np.exp(-(((x - w * .42) / (w * .55)) ** 2 + ((y - h * .32) / (h * .6)) ** 2)) - luz * .45)[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
