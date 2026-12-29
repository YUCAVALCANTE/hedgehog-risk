"""Gera as imagens do jogo em img/. Uso: python3 ferramentas/arte/montar.py [grupo...] (grupos: ui bichos mundos cena selos logo icones)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fio import *
import bichos, mundos, pecas, cena
IMG = Path(__file__).resolve().parents[2] / "img"
def corta(im):
    b = im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox(); return im.crop(b)
def parede(): madeira(1024, 1024, 8, 5, (70, 45, 30)).save(IMG / "parede.webp", quality=80, method=6)
def tabua(): madeira(900, 900, 1, 11, (66, 43, 29)).save(IMG / "tabua.webp", quality=78, method=6)
def folha(): pecas.papel(512, 512).save(IMG / "papel.webp", quality=72, method=6)
def ripa(): madeira(1024, 72, 1, 9, (48, 31, 22)).save(IMG / "ripa.webp", quality=82, method=6)
def btn(n, c): pecas.botao(c).salvar(IMG / f"btn-{n}.webp", 360)
def opc(t): pecas.cartao(t).salvar(IMG / {"opc": "opc.webp", "placa": "placa.webp"}.get(t, f"opc-{t}.webp"), 360)
def mold(): pecas.moldura().salvar(IMG / "moldura.webp", 480)
def bicho(n, h):
    f = {"hedgehog": bichos.ouriço, "zila": bichos.zila, "nico": bichos.nico}[n]; suf = "" if h == "normal" else f"-{h}"; q = f(h, 2); L = {"hedgehog": 900, "zila": 460, "nico": 540}[n]; im = q.salvar(None, q.w * 2); rosto = f(h, 2, chave=False).salvar(None, q.w * 2) if n == "nico" else im
    cx, cy, R = {"hedgehog": (672, 402, 252), "zila": (280, 235, 185), "nico": (400, 232, 165)}[n]; im.resize((L, round(L * q.h / q.w)), Image.LANCZOS).save(IMG / f"{n}{suf}.webp", quality=86, method=6); retrato(rosto, cx * 2, cy * 2, R * 2, f"retrato-{n}{suf}")
def retrato(im, cx, cy, R, nome):
    T = 640; rec = im.crop((cx - R, cy - R, cx + R, cy + R)).resize((T, T), Image.LANCZOS); f = madeira(T, T, 3, 7, (104, 70, 46)).convert("RGBA"); f.alpha_composite(rec); m = Image.new("L", (T, T), 0)
    from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((26, 26, T - 26, T - 26), fill=255); f.putalpha(m.filter(ImageFilter.GaussianBlur(1))); q = Quadro(T, T, 1, 3, 6); N = elipse(T / 2, T / 2, 292, 292, 0, 40)
    for k, c in ((1, "cru"), (3, "vermelho"), (2, "cru")): [q.fio(N[i], N[(i + k) % 40], c, 6) for i in range(40)]
    q.pregos(N, 8); a = q.salvar(None); f.alpha_composite(a); f.resize((220, 220), Image.LANCZOS).save(IMG / f"{nome}.webp", quality=86, method=6)
def bola():
    q = bichos.bola(2); im = q.salvar(None, 1400); im.resize((700, 640), Image.LANCZOS).save(IMG / "hedgehog-bola.webp", quality=86, method=6); retrato(im, 780, 690, 400, "retrato-hedgehog-bola")
def voz(): q = pecas.voz(); im = q.salvar(None, 800); im.resize((400, 360), Image.LANCZOS).save(IMG / "voz.webp", quality=86, method=6); retrato(im, 400, 310, 345, "retrato-voz")
def mundo(n, e): mundos.figura(n, e).salvar(IMG / f"mundo-{n:02d}{'' if e == 'pronto' else '-' + e}.webp", 560, q=84)
def cenario(): cena.cena(1.5).resize((2000, 1200), Image.LANCZOS).save(IMG / "cena.webp", quality=82, method=6)
def selo(k): pecas.selo(*pecas.SELOS[k]).salvar(IMG / "selos" / f"{k}.webp", 240)
def logo(): corta(pecas.logo().salvar(None, 1120)).save(IMG / "logo.webp", quality=88, method=6)
def icones():
    q = bichos.bola(2); im = corta(q.salvar(None, 1400)); f = madeira(1024, 1024, 4, 5, (104, 70, 46)).convert("RGBA"); k = 900 / max(im.size); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); f.alpha_composite(im, ((1024 - im.width) // 2, (1024 - im.height) // 2)); f = f.convert("RGB")
    for n, t in (("icone-512.png", 512), ("icone-192.png", 192), ("apple-touch-icon.png", 180), ("favicon-32.png", 32)): f.resize((t, t), Image.LANCZOS).save(IMG / n, optimize=True)
GRUPOS = {"tabua": [(tabua,)], "ui": [(parede,), (tabua,), (folha,), (ripa,), (mold,)] + [(btn, n, c) for n, c in (("vermelho", (176, 38, 30)), ("petroleo", (18, 92, 101)), ("amarelo", (240, 182, 52)), ("cru", (240, 226, 196)))] + [(opc, t) for t in ("opc", "sel", "certa", "errada", "placa")],
          "bichos": [(bicho, n, h) for n in ("hedgehog", "zila", "nico") for h in ("normal", "feliz", "preocupa")] + [(bola,), (voz,)], "mundos": [(mundo, n, e) for n in range(1, 11) for e in ("pregos", "fios", "pronto")], "cena": [(cenario,)], "selos": [(selo, k) for k in pecas.SELOS], "logo": [(logo,)], "icones": [(icones,)]}
if __name__ == "__main__":
    (IMG / "selos").mkdir(parents=True, exist_ok=True); fila = [t for g in (sys.argv[1:] or GRUPOS) for t in GRUPOS[g]]
    with ProcessPoolExecutor() as ex: [f.result() for f in [ex.submit(t[0], *t[1:]) for t in fila]]
    print(len(fila), "peças", sum(p.stat().st_size for p in IMG.rglob("*.*")) // 1024, "KB")
