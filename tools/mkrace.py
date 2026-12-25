"""Graficos y tablas de Bottle Racer: pista en perspectiva, horizonte, auto, botellas y arboles.

La pista se dibuja recta en las dos tablas de nombres (cordon rojo con linea central / cordon blanco sin linea).
El ROM elige tabla y desplazamiento cada 2 lineas: asi salen las curvas y el movimiento.
"""
import numpy as np

from mkchr import F, art, enc, glyph

N = 52                      # tramos de 2 lineas
HORIZON = 128               # primera linea de la pista
A = 65000                   # profundidad = A / (y + 8)
width = lambda y: 6 + 0.72 * y


def road(kind):
    """112 x 256 pixeles. 0 pasto, 1 asfalto, 2 blanco, 3 rojo."""
    im = np.zeros((112, 256), int)
    x = np.arange(256) + 0.5 - 128
    for y in range(112):
        w, d = width(y), np.abs(x)
        im[y][d < w] = 1
        # cerca del horizonte las franjas serian mas finas que un tramo: ahi las lineas son continuas
        far = y < 26
        im[y][(d >= w) & (d < w + max(1.5 if y >= 10 else 1, w * 0.10))] = 3 if kind == 0 and not far else 2
        if y < 12:
            im[y][128] = 2
        elif far or kind == 0:
            im[y][d < max(0.6, w * 0.03)] = 2
    return im


def sky():
    """128 x 256, se repite en horizontal. 1 cielo, 2 montanas, 3 nieve y nubes."""
    im = np.ones((128, 256), int)
    for cx, cy, s in ((40, 52, 1), (168, 44, 1)):
        for dx, r in ((-10, 4), (0, 7), (10, 5)):
            yy, xx = np.mgrid[0:128, 0:256]
            im[((xx - cx - dx) ** 2 / 2 + (yy - cy) ** 2 < r * r) & (yy <= cy + 2)] = 3
    peaks = [(28, 30), (76, 20), (120, 34), (176, 24), (224, 32)]
    for x in range(256):
        for px, h in peaks:
            for off in (-256, 0, 256):
                t = h - abs(x - px - off) * 0.75
                if t > 0:
                    top = int(128 - 4 - t)
                    im[top:, x] = np.where(im[top:, x] == 3, 3, 2)
                    if h - abs(x - px - off) * 0.75 > h - 7:
                        im[top:128 - 4 - h + 9 + (x % 4 > 1), x] = 3
    im[124:] = 2
    return im


def bottle(w, h):
    px = np.zeros((h, w), int)
    c = (w - 1) / 2
    for y in range(h):
        t = y / (h - 1)
        r = 0.20 if t < 0.32 else 0.20 + (t - 0.32) * 2 if t < 0.46 else 0.46
        for x in range(w):
            d = (x - c) / w
            if abs(d) <= r:
                v = 2
                if t < 0.10 or 0.60 < t < 0.78:
                    v = 3                                   # tapa y etiqueta
                elif d > r - 1.6 / w and w > 8:
                    v = 1                                   # sombra
                elif w > 8 and -r + 1 / w < d < -r + 3 / w:
                    v = 3                                   # brillo
                px[y][x] = v
    if h > 8:
        px[-1] = np.where(px[-1] > 0, 1, 0)
    return px


def tree(w, h):
    px = np.zeros((h, w), int)
    c = (w - 1) / 2
    for y in range(h):
        t = y / (h - 1)
        for x in range(w):
            d = abs(x - c) / w
            if t > 0.86:
                px[y][x] = 1 if d < 0.10 else 0
            elif w == 8:                                    # lejos: un triangulo simple
                if d < 0.10 + t * 0.42:
                    px[y][x] = 1 if x > 4 else 2
            elif d < 0.08 + ((t * 3) % 1) * 0.22 + t * 0.22:
                px[y][x] = 1 if x > c + w * 0.12 or (x + y) % 5 == 0 else 2
    return px


CAR = """      xxxxxxxxxx
     xxooooooooo
    xxoooooooooo
    x...........
   xx...........
   x............
  xx............
  xooooooooooooo
 xoooooooooooooo
 xoxxxxxxxxxxxxx
xoooooooooooooox
xoxxxxoooooooooo
xoxxxxooo.......
xoxxxxooo.xxxxxx
xoooooooo.xxxxxx
xooooooooo......
xooooooooooooooo
................
.......xx.......
................
xxxxxx          
xxxxxx          
xxxxxx          
 xxxx           """


# rivales: mitad izquierda, la derecha se espeja. x oscuro, o carroceria, . blanco
RIVAL = {
    (24, 16): """    xxxxxxxx
   xxooooooo
   x........
  xx........
  x.........
 xoooooooooo
xooooooooooo
xoxxxooooooo
xoxxxoo.....
xoooooo.xxxx
xoooooo.....
............
....x.......
xxxxx
xxxx
 xx""",
    (16, 16): """  xxxxxx
  xooooo
 xx.....
 x......
 xoooooo
xooooooo
xoxxoo..
xoxxoo.x
xooooo..
........
xxx
xxx""",
    (16, 8): """   xxxxx
   x....
  xooooo
  xoxoo.
  xooooo
  ......
  xx
  xx""",
    (8, 8): """ xxx
 x..
xooo
xoo.
....
xx""",
}


def rival(w, h):
    rows = RIVAL[w, h].split("\n")
    px = np.array([[" xo.".index(c) for c in r.ljust(w // 2)] for r in rows])
    px = np.vstack([np.zeros((h - len(px), w // 2), int), px])   # apoyado abajo
    return np.hstack([px, px[:, ::-1]])


def speaker(w, h, loud=False):
    """Parlante con ruedas: caja negra, tweeter y woofer. loud = el cono sale con el golpe."""
    px = np.zeros((h, w), int)
    m = 2 if w == 24 else 1
    bw, bh = w - 2 * m, {24: 21, 16: 14}.get(w, 10 if h == 16 else 7)
    top = h - bh - (3 if w == 24 else 2 if w == 16 else 1)
    px[top:top + bh, m:m + bw] = 1
    px[h - (h - top - bh):, m:m + bw] = 0
    k = max(1, w // 6)                                      # ruedas
    px[top + bh:, m:m + k] = px[top + bh:, w - m - k:w - m] = 1
    px[top + bh - 1, m:m + bw] = 3                          # paragolpes
    c = (w - 1) / 2
    yy, xx = np.mgrid[0:h, 0:w]
    for cy, r in ((top + bh * 0.20, w * 0.10), (top + bh * 0.62, w * 0.27)):
        cy = round(cy * 2) / 2
        d = np.hypot(xx - c, yy - cy)
        px[d <= r + 0.5] = 3
        px[d <= r - 0.6] = 2 if loud else 1
        px[d <= r * 0.45] = 3 if loud else 2
    if w == 24:
        px[top + 1, [m + 1, w - m - 2]] = px[top + bh - 3, [m + 1, w - m - 2]] = 3
    return px


def cut(px):
    """Matriz a lista de tiles, por filas."""
    h, w = px.shape
    return [px[y:y + 8, x:x + 8].tolist() for y in range(0, h, 8) for x in range(0, w, 8)]


def build():
    """Devuelve (chr de fondo, chr de sprites, tablas para el ensamblador)."""
    tiles, index = [], {}

    def tid(t):
        k = str(t)
        if k not in index:
            index[k] = len(tiles)
            tiles.append(t)
        return index[k]

    tid(np.zeros((8, 8), int).tolist())
    top = [tid(t) for t in cut(sky())]
    maps = [[tid(t) for t in cut(road(k))] for k in (0, 1)]
    print(f"Bottle Racer: {len(tiles)} de 256 tiles de fondo")
    assert len(tiles) <= 256
    bg = b"".join(enc(t) for t in tiles).ljust(4096, b"\0")

    blank = [[0] * 8] * 8
    sp = [blank]
    for ch in "0123456789":                                   # 1-10: digitos blancos con sombra
        g = glyph(F[ord(ch) - 32], 3)
        s = [[g[y][x] or (1 if y and x and g[y - 1][x - 1] else 0) for x in range(8)] for y in range(8)]
        sp.append(s)
    m = " .ox"
    sp.append(art(["  xxxx", " x....x", "x..x...x", "x..x...x", "x..xxx.x", "x......x", " x....x", "  xxxx"], m))   # 11 reloj
    sp.append(art([" xx..xx", " xx..xx", " ..xx..", " ..xx..", " xx..xx", " x", " x", " x"], m))                      # 12 bandera
    sp.append([[0] * 8] * 7 + [[3, 3, 3, 3, 0, 0, 0, 0]])                                                          # 13 sprite 0
    base = {}
    car = np.array([[m.index(c) for c in r.ljust(16)] for r in CAR.replace("*", "x").split("\n")])
    # en el auto: x negro->1, o rojo->2, . blanco/gris->3
    base["car"] = len(sp)
    sp += cut(np.select([car == 3, car == 2, car == 1], [1, 2, 3], 0))
    sizes = [(8, 8), (8, 16), (16, 24), (16, 32)]
    for n, f in (("bot", bottle), ("tree", tree)):
        base[n] = []
        for w, h in sizes:
            base[n].append(len(sp))
            sp += cut(f(w, h))
    small_ = [(8, 8), (16, 8), (16, 16), (24, 16)]
    base["car2"] = []
    for w, h in small_:
        base["car2"].append(len(sp))
        sp += cut(rival(w, h))
    spk = [(8, 8), (8, 16), (16, 16), (24, 24)]
    for n, loud in (("spk", False), ("loud", True)):
        base[n] = []
        for w, h in spk:
            base[n].append(len(sp))
            sp += cut(speaker(w, h, loud))
    assert len(sp) <= 256
    spr = b"".join(enc(t) for t in sp).ljust(4096, b"\0")

    line = [2 * i + 1 for i in range(N)]
    lanes = [-0.66, -0.33, 0, 0.33, 0.66, -1.45, 1.45]
    y_of = lambda rel: (lambda y: 255 if y >= 104 else max(0, round(y)))(A / rel - 8)
    t = dict(
        r_sky=top, r_roada=maps[0], r_roadb=maps[1],
        r_curve=[round(c / 15 * 88 * (1 - i / (N - 1)) ** 2) for c in range(16) for i in range(N)],
        r_ztab=[int(A / (y + 8)) & 255 for y in line],
        r_off=[round(k * width(y)) for k in lanes for y in line],
        r_near=[y_of(8 * k + 4) for k in range(256)],
        r_far=[y_of(32 * k + 16) for k in range(64, 256)],
    )
    words = dict(
        r_cur=[f"r_curve+{c * N}" for c in range(16)],
        r_lan=[f"r_off+{k * N}" for k in range(len(lanes))],
    )
    const = dict(R_N=N, R_CAR=base["car"])
    # por clase (botella, arbol, auto, parlante, parlante con golpe) y tamano
    classes = [sizes, sizes, small_, spk, spk]
    small = dict(r_objb=sum((base[n] for n in ("bot", "tree", "car2", "spk", "loud")), []),
                 r_szw=[w // 8 for c in classes for w, h in c], r_szr=[h // 8 for c in classes for w, h in c],
                 r_szc=[w // 2 for c in classes for w, h in c],
                 r_szh=[h + (2 if i == 4 else 0) for i, c in enumerate(classes) for w, h in c])
    return bg, spr, t, words, const, small
