"""Cuartos de fondo de Bottle Shooter: uno por nivel, en tonos apagados para que las botellas y los disparos resalten.

Cada cuarto ocupa las filas 6 a 27 de la pantalla (256x176) y tiene su propio banco de CHR, junto con las letras.
Se dibujan con los colores 4 a 14 y despues nescolor.py los pasa a 3 paletas de la NES.
"""
import sys

import numpy as np

from mkchr import enc
from nescolor import BLACK, RGB, attributes, nearest, palettes, tiles

W, H, TOP = 256, 176, 6                         # ocupa las filas 6 a 27
FLOOR = 152                                     # donde termina la pared
WALL, SHADE, MOTIF, WOOD, WOODL, FLO, FLOL, FRAME, A, B, C = range(4, 15)
Y, X = np.mgrid[0:H, 0:W]

# pared, sombra, dibujo de la pared, madera, madera clara, piso, linea del piso, marco, y tres colores de los cuadros y ventanas
PALS = [
    [(0, 0, 1), (0, 0, 0), (0, 1, 1), (1, 0, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0), (1, 1, 1), (0, 1, 1), (1, 1, 2), (2, 2, 2)],      # azul
    [(1, 0, 0), (0, 0, 0), (1, 0, 1), (1, 1, 0), (2, 1, 0), (1, 1, 0), (0, 0, 0), (2, 1, 0), (0, 0, 1), (1, 1, 1), (2, 2, 1)],      # bordo
    [(0, 1, 0), (0, 0, 0), (0, 1, 1), (1, 0, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0), (1, 1, 0), (0, 0, 1), (1, 1, 1), (2, 2, 1)],      # verde
    [(1, 0, 1), (0, 0, 0), (0, 0, 1), (0, 0, 1), (1, 1, 1), (0, 0, 1), (0, 0, 0), (1, 1, 1), (0, 1, 1), (1, 1, 2), (1, 1, 1)],      # violeta
    [(0, 1, 1), (0, 0, 0), (0, 0, 1), (1, 1, 1), (1, 1, 2), (1, 1, 1), (0, 0, 0), (1, 1, 1), (0, 0, 1), (0, 1, 2), (2, 2, 2)],      # verde azulado
    [(1, 1, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0), (2, 1, 0), (1, 0, 0), (0, 0, 0), (2, 1, 0), (0, 1, 1), (1, 1, 1), (2, 2, 1)],      # ocre
]


def rect(p, x, y, w, h, c):
    p[y:y + h, x:x + w] = c


def disc(p, x, y, r, c, box=None):
    m = (X - x + .5) ** 2 + (Y - y + .5) ** 2 < r * r
    if box:
        m &= (X >= box[0]) & (X < box[0] + box[2]) & (Y >= box[1]) & (Y < box[1] + box[3])
    p[m] = c


def frame(p, x, y, w, h, inside):
    """Marco con sombra."""
    rect(p, x + 2, y + 2, w, h, SHADE)
    rect(p, x, y, w, h, FRAME)
    rect(p, x + 2, y + 2, w - 4, h - 4, SHADE)
    rect(p, x + 3, y + 3, w - 6, h - 6, inside)


def base(motif, floor):
    p = np.where((X + Y) % 2, WALL, 0)           # trama con negro: mitad de brillo
    p[motif] = MOTIF
    rect(p, 0, 0, W, 3, WOOD)
    rect(p, 0, 3, W, 1, SHADE)
    rect(p, 0, FLOOR - 8, W, 1, WOODL)
    rect(p, 0, FLOOR - 7, W, 6, WOOD)
    rect(p, 0, FLOOR - 1, W, 1, SHADE)
    rect(p, 0, FLOOR, W, H - FLOOR, FLO)
    y, x = Y - FLOOR, X
    p[(y >= 0) & ((x + y) % 2 == 0)] = 0
    if floor == "tabla":
        p[(y >= 0) & ((y % 8 == 7) | ((x + y // 8 * 24) % 64 == 0))] = FLOL
    else:
        p[(y >= 0) & (((x // 8 + y // 4) % 2) == 0)] = FLOL
    return p


def window(p, x, y, w=64, h=64):
    """Ventana de noche con luna y estrellas."""
    frame(p, x, y, w, h, A)
    disc(p, x + w - 18, y + 17, 7, C)
    disc(p, x + w - 21, y + 15, 6, A)
    for a, b in ((10, 11), (22, 24), (13, 38), (43, 37), (25, 8), (52, 50)):
        p[y + b, x + a] = C
    disc(p, x + 14, y + h + 14, 28, SHADE, (x + 3, y + 3, w - 6, h - 6))
    disc(p, x + 48, y + h + 20, 30, SHADE, (x + 3, y + 3, w - 6, h - 6))
    rect(p, x + w // 2 - 1, y, 2, h, FRAME)
    rect(p, x, y + h // 2 - 1, w, 2, FRAME)
    rect(p, x - 4, y + h, w + 8, 4, WOODL)
    rect(p, x - 4, y + h + 4, w + 8, 1, SHADE)


def skyline(p, x, y, w=96, h=56):
    """Ventanal con edificios."""
    frame(p, x, y, w, h, A)
    for i, t in enumerate((26, 38, 18, 32, 22, 42, 28, 16, 34, 24, 30)):
        a = x + 4 + i * 8
        rect(p, a, y + h - 3 - t, 8, t, SHADE if i % 2 else MOTIF)
        for k in range(4, t - 3, 6):
            if (i * 7 + k) % 4:
                rect(p, a + 2 + (i + k) % 2 * 3, y + h - t + k - 3, 2, 2, B)
    for q in (1, 2):
        rect(p, x + w * q // 3 - 1, y, 2, h, FRAME)


def bottle_pic(p, x, y, w=40, h=56):
    """Naturaleza muerta: una botella y una fruta."""
    frame(p, x, y, w, h, A)
    rect(p, x + 3, y + h - 15, w - 6, 12, WOOD)
    rect(p, x + 15, y + 9, 4, 12, B)
    rect(p, x + 12, y + 20, 10, 24, B)
    rect(p, x + 14, y + 22, 2, 18, C)
    rect(p, x + 13, y + 29, 8, 7, WOODL)
    disc(p, x + 28, y + 39, 6, WOODL)
    disc(p, x + 27, y + 37, 2, C)


def blocks(p, x, y, w=64, h=48):
    """Abstracto de rectangulos."""
    frame(p, x, y, w, h, B)
    for a, b, c, d, e in ((3, 3, 21, 18, A), (26, 3, 14, 18, WOODL), (42, 3, 19, 26, MOTIF), (3, 23, 21, 22, C), (26, 31, 35, 14, A), (26, 23, 14, 6, SHADE)):
        rect(p, x + a, y + b, c, d, e)
    for a in (24, 40):
        rect(p, x + a, y + 3, 2, h - 6, SHADE)
    rect(p, x + 3, y + 21, 37, 2, SHADE)
    rect(p, x + 26, y + 29, 35, 2, SHADE)


def circles(p, x, y, w=48, h=48):
    """Abstracto de circulos."""
    frame(p, x, y, w, h, SHADE)
    box = (x + 3, y + 3, w - 6, h - 6)
    for r, c in ((26, A), (20, B), (14, A), (8, C), (4, SHADE)):
        disc(p, x + w // 2, y + h // 2, r, c, box)


def hills(p, x, y, w=72, h=48):
    """Paisaje con sol."""
    frame(p, x, y, w, h, A)
    box = (x + 3, y + 3, w - 6, h - 6)
    disc(p, x + 50, y + 19, 9, C, box)
    for cx, cy, r, c in ((18, 62, 36, B), (58, 66, 36, WOOD), (30, 74, 36, SHADE)):
        disc(p, x + cx, y + cy, r, c, box)


def shelf(p, x, y, w=72):
    """Repisa con botellas."""
    for i, (hh, c) in enumerate(((20, B), (16, WOOD), (22, A), (18, B), (14, FRAME), (20, WOOD))):
        a = x + 5 + i * 11
        rect(p, a, y - hh + 7, 7, hh - 7, c)
        rect(p, a + 2, y - hh, 3, 8, c)
        rect(p, a + 1, y - hh + 9, 1, hh - 11, SHADE if c == FRAME else FRAME)
    rect(p, x, y, w, 3, WOODL)
    rect(p, x, y + 3, w, 2, SHADE)


def books(p, x, y, w=72, h=80):
    """Biblioteca contra el piso."""
    rect(p, x, y, w, h, WOOD)
    rect(p, x, y, w, 2, WOODL)
    for n in range(3):
        a, r = y + 5 + n * 24, n % 2            # el primer estante y el tercero son iguales: menos tiles
        rect(p, x + 4, a, w - 8, 20, SHADE)
        k = x + 5
        for i in range(12):
            t, hh = 4 + (i * 3 + r) % 3, 13 + (i * 5 + r * 3) % 6
            if k + t > x + w - 5:
                break
            if (i + r * 2) % 7 != 5:
                rect(p, k, a + 20 - hh, t - 1, hh, (A, B, MOTIF, WOODL, FRAME)[(i * 2 + r) % 5])
            k += t


def rooms():
    out = []
    p = base((X + Y // 8 * 8) % 16 == 0, "tabla")                               # 1: ventana de noche y cuadro
    window(p, 32, 48)
    circles(p, 168, 56)
    out.append(p)
    p = base((X % 16 < 2), "tabla")                                             # 2: botella en un cuadro y repisa
    bottle_pic(p, 48, 48)
    shelf(p, 144, 88)
    out.append(p)
    p = base(((X % 16 == 8) & (Y % 16 < 3)) | ((Y % 16 == 1) & (abs(X % 16 - 8) < 2)), "damero")      # 3: biblioteca y paisaje
    books(p, 24, 64)
    hills(p, 144, 48)
    out.append(p)
    p = base((X + Y) % 16 == 0, "damero")                                       # 4: ventanal de ciudad y abstracto
    skyline(p, 24, 48)
    blocks(p, 160, 48)
    out.append(p)
    p = base((X % 16 == 0) | (Y % 8 == 0), "damero")                            # 5: azulejos, ventana y repisa
    shelf(p, 32, 88)
    window(p, 160, 48)
    out.append(p)
    p = base((abs(X % 16 - 8) == Y % 8) & (Y % 16 < 8), "tabla")                # 6: art deco, abstracto y paisaje
    blocks(p, 48, 56)
    hills(p, 144, 56)
    out.append(p)
    return out


DARK = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x00, 0x0F, 0x10, 0x17, 0x18, 0x11, 0x1C]


def convert(k, p):
    """Cuarto k -> (paletas 1-3, cuadros de 16x16, pixeles)."""
    rgb = np.array([(0, 0, 0)] * 4 + PALS[k] + [(0, 0, 0)]) * 85
    rgb[(rgb == (0, 0, 85)).all(1)] = RGB[0x0C]                                    # el azul mas oscuro no existe en la NES
    col = [BLACK if not c.any() else v for c, v in zip(rgb, nearest(rgb, DARK))]
    return palettes(p, col, 3)


def build(first, font):
    """first: primer tile libre; font: tiles de las letras. Devuelve (bancos CHR, datos, paletas de fondo).

    Datos de cada cuarto: mapa de 22 filas (704 bytes) y los 64 bytes de atributos de toda la pantalla.
    """
    chars, data, pals, info = [], b"", [], []
    for k, p in enumerate(rooms()):
        tri, pick, px = convert(k, p)
        t, m, _, merged = tiles(px, 256 - first)
        info.append(len(t) + merged)
        chars.append((font + b"".join(enc(v.tolist()) for v in t)).ljust(4096, b"\0"))
        full = np.zeros((16, 16), int)
        full[TOP // 2:TOP // 2 + H // 16] = pick + 1
        data += bytes((m + first).astype("u1").ravel().tolist()) + bytes(attributes(full).ravel().tolist())
        pals += [0x0F, 0x00, 0x16, 0x30] + [v for q in tri for v in (0x0F, *q)]
    print(f"Bottle Shooter: {len(chars)} cuartos de {info} tiles (entran {256 - first})")
    return chars, data, pals


def preview():
    out = []
    for k, p in enumerate(rooms()):
        tri, pick, px = convert(k, p)
        t, m, _, _ = tiles(px, 192)
        img = np.zeros((H, W), int)
        for y in range(H // 8):
            for x in range(W // 8):
                img[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = t[m[y, x]]
        lut = np.array([(BLACK, *q) for q in tri])
        out.append(RGB[lut[np.repeat(np.repeat(pick, 16, 0), 16, 1), img]].astype("u1"))
    return out


if __name__ == "__main__":                      # vista: python tools/rooms.py vista.png
    from PIL import Image
    v = preview()
    Image.fromarray(np.vstack([np.hstack(v[:3]), np.hstack(v[3:])])).resize((1536, 704), 0).save(sys.argv[1])
