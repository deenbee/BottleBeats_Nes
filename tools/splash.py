"""Datos de la pantalla de inicio: imagen de assets/splash.npz, pads que caen de la botella y pila que crece.

La imagen es la de Master System: aca se la centra en 256x240, se le quita el degradado y se la pasa a 4 paletas.
"""
import os

import numpy as np

import nescolor
from mkchr import F, enc

TOP = 24                                        # filas de pixeles que se agregan arriba
STREAM, POINTS, SIZES = 40, 120, (4, 5, 6, 7, 8)
# paletas de fondo: botella, logo, textos y pila. Sprites: rojo, amarillo, verde y celeste
BG = [(0x0F, 0x1C, 0x27, 0x10), (0x0F, 0x2C, 0x3C, 0x30), (0x0F, 0x00, 0x28, 0x30), (0x0F, 0x16, 0x28, 0x2C)]
SP = [(0x0F, 0x16, 0x06, 0x30), (0x0F, 0x28, 0x18, 0x30), (0x0F, 0x2A, 0x1A, 0x30), (0x0F, 0x2C, 0x1C, 0x30)]
# color del dibujo original -> color de cada paleta
LUTS = [{3: 1, 4: 3, 5: 3, 6: 1, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3, 15: 0}, {10: 3, 11: 2, 12: 1, 13: 1}, {10: 3, 14: 2}]


def pad(n):
    p = np.zeros((8, 8), int)
    o = (8 - n) // 2
    s = np.full((n, n), 1)
    s[-1], s[:, -1] = 2, 2
    s[0, :-1], s[:-1, 0] = 3, 3
    p[o:o + n, o:o + n] = s
    return p


def picture():
    """(pixeles 0-3, paleta de cada cuadro de 16x16), 240x256."""
    z = np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "splash.npz"))
    src = np.zeros((240, 256), int)
    src[TOP:TOP + 192] = z["pix"]
    src[TOP + 157:TOP + 168, :140] = 0                                       # el texto de la edicion se escribe aca
    for i, ch in enumerate("NES EDITION"):
        g = F[ord(ch) - 32]
        for x in range(5):
            for y in range(7):
                if int(g[x * 2:x * 2 + 2], 16) >> y & 1:
                    src[TOP + 159 + y, 14 + i * 6 + x] = 14
    pick = np.zeros((16, 16), int)
    pick[7:11, :10] = 1                                                      # filas 112 a 175: logo
    pick[7, 9] = 0                                                           # el pico de la botella
    pick[11:, :] = 2
    pick[11:, 8:] = pick[13:, 7:] = 3
    luts = np.zeros((4, 16), int)
    for k, l in enumerate(LUTS):
        for a, b in l.items():
            luts[k, a] = b
    big = np.repeat(np.repeat(pick, 16, 0), 16, 1)[:240]
    return luts[big, src], pick


def build():
    """Devuelve (chr de fondo, chr de sprites, texto de las tablas)."""
    px, pick = picture()
    flat = []
    for c in (1, 2, 3):                                                      # pads de la pila: un color cada uno, con borde negro
        p = np.full((8, 8), c)
        p[-1], p[:, -1] = 0, 0
        flat.append(p)
    t, m, ids, merged = nescolor.tiles(px, 256, keep=[np.zeros((8, 8), int)] + flat)
    assert not merged, merged
    nt = bytes(m.astype("u1").ravel().tolist()) + bytes(nescolor.attributes(pick).ravel().tolist())
    full = [v for p in BG + SP for v in p]
    fades = [[0x0F if v == 0x0F or v - 16 * k < 0 else v - 16 * k for v in full] for k in (3, 2, 1, 0)]
    from build import byte_rows
    o = [".bank 2\nsp_pals:\n", byte_rows(sum(fades, [])), "sp_nt:\n", byte_rows(nt)]
    s = np.arange(POINTS) / (POINTS - 1)
    x, y = np.round(156 + 32 * s ** .6 - 4).astype(int), np.round(TOP + 88 + 96 * s ** 1.5 - 4).astype(int)
    size = np.minimum(len(SIZES) - 1, (s * 8).astype(int))
    o += ["sp_px:\n", byte_rows(x), "sp_py:\n", byte_rows(y - 1), "sp_pt:\n", byte_rows(size + 1)]
    sway = np.random.default_rng(3).integers(-4, 5, STREAM)
    o += ["sp_dx:\n", byte_rows(sway), "sp_dc:\n", byte_rows(i * 5 % 4 for i in range(STREAM))]
    # pila: de la fila de abajo a la punta, y en cada fila desde el centro
    pile = sorted(((c, r) for r, w in enumerate((8, 6, 4, 2, 1)) for c in range(23 - w, 24 + w)), key=lambda p: (p[1], abs(p[0] - 23)))
    row = lambda r: 26 - r
    for n, f in (("lo", lambda c, r: row(r) * 32 + c & 255), ("hi", lambda c, r: 0x20 + (row(r) * 32 + c >> 8)),
                 ("t", lambda c, r: ids[1 + (c * 5 + r * 2) % 3]), ("y", lambda c, r: row(r) * 8 - 8)):
        o += [f"sp_l{n}:\n", byte_rows(f(c, r) for c, r in pile)]
    o.append(f"SP_N = {STREAM}\nSP_PTS = {POINTS}\nSP_GAP = {POINTS // STREAM}\nSP_PILE = {len(pile)}\n")
    print(f"Pantalla de inicio: {len(t)} de 256 tiles")
    chars = [b"".join(enc(v.tolist()) for v in k).ljust(4096, b"\0") for k in (t, [np.zeros((8, 8), int)] + [pad(n) for n in SIZES])]
    return chars, "".join(o)


if __name__ == "__main__":                      # vista: python tools/splash.py vista.png
    import sys

    from PIL import Image
    px, pick = picture()
    Image.fromarray(nescolor.RGB[np.array(BG)[np.repeat(np.repeat(pick, 16, 0), 16, 1)[:240], px]].astype("u1")).resize((512, 480), 0).save(sys.argv[1])
