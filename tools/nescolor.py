"""Paso de dibujos a los limites de la NES: 4 colores por tile y una paleta por cuadro de 16x16."""
from itertools import combinations

import numpy as np

# colores de la PPU en RGB, por numero ($00 a $3F)
RGB = np.array([int(h[i:i + 2], 16) for h in """
626262 001FB2 2404C8 5200B2 730076 800024 730B00 522800 244400 005700 005C00 005324 003C76 000000 000000 000000
ABABAB 0D57FF 4B30FF 8A13FF BC08D6 D21269 C72E00 9D5400 607B00 209800 00A300 009942 007DB4 000000 000000 000000
FFFFFF 53AEFF 9085FF D365FF FF57FF FF5DCF FF7757 FA9E00 BDC700 7AE700 43F611 26EF7E 2CD5F6 4E4E4E 000000 000000
FFFFFF B6E1FF CED1FF E9C3FF FFBCFF FFBDF4 FFC6C3 FFD59A E9E681 CEF481 B6FB9A A9FAC3 A9F0F4 B8B8B8 000000 000000
""".split() for i in (0, 2, 4)]).reshape(64, 3)
BLACK = 0x0F


def dist(a, b):
    """Distancia entre colores; el brillo pesa mas."""
    a, b = np.asarray(a, float)[..., None, :], np.asarray(b, float)
    d = a - b
    return (d ** 2 * (3, 4, 2)).sum(-1) + 6 * (d * (.3, .59, .11)).sum(-1) ** 2


def nearest(rgb, allowed):
    return [allowed[i] for i in dist(rgb, RGB[allowed]).argmin(-1)]


def palettes(px, colors, n):
    """px: indices; colors: color de la NES de cada indice. Elige n paletas de 3 colores (mas el negro).

    Devuelve (paletas, paleta de cada cuadro de 16x16, pixeles 0-3).
    """
    colors = np.array(colors)
    h, w = px.shape
    img = colors[px]
    used = [c for c in sorted(set(img.ravel().tolist())) if c != BLACK]
    used += [BLACK] * (3 - len(used))
    trip = [t for t in combinations(used, 3)]
    val = sorted(set(img.ravel().tolist()))
    cost = np.stack([dist(RGB[val], RGB[[BLACK, *t]]).min(-1) for t in trip])       # terna x color
    blocks = img.reshape(h // 16, 16, w // 16, 16).swapaxes(1, 2).reshape(-1, 256)
    cnt = np.stack([(blocks == v).sum(1) for v in val], 1)
    err = cost @ cnt.T                                                             # terna x cuadro
    best = None
    chosen = []
    for _ in range(n):                                                             # de a una, y despues se revisan
        cur = err[chosen].min(0) if chosen else np.full(err.shape[1], np.inf)
        chosen.append(int(np.minimum(err, cur).sum(1).argmin()))
    for _ in range(4):
        for k in range(n):
            rest = [c for i, c in enumerate(chosen) if i != k]
            cur = err[rest].min(0) if rest else np.full(err.shape[1], np.inf)
            chosen[k] = int(np.minimum(err, cur).sum(1).argmin())
    pick = err[chosen].argmin(0).reshape(h // 16, w // 16)
    out = np.zeros_like(px)
    for i, c in enumerate(chosen):
        lut = np.zeros(64, int)
        lut[val] = dist(RGB[val], RGB[[BLACK, *trip[c]]]).argmin(-1)
        m = np.repeat(np.repeat(pick == i, 16, 0), 16, 1)
        out[m] = lut[img[m]]
    return [trip[c] for c in chosen], pick, out


def tiles(px, room, keep=()):
    """Corta en tiles sin repetir. Si no entran en `room`, junta los mas parecidos. Devuelve (tiles, mapa)."""
    h, w = px.shape
    cut = px.reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(-1, 64)
    pats, inv, cnt = np.unique(np.vstack([*[np.asarray(k).reshape(1, 64) for k in keep], cut]), axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    pats, cnt = pats.astype(int), cnt.astype(float)
    alive = np.ones(len(pats), bool)
    to = np.arange(len(pats))
    d = ((pats[:, None] - pats[None]) != 0).sum(-1).astype(float) + ((pats[:, None] > 0) != (pats[None] > 0)).sum(-1)
    np.fill_diagonal(d, np.inf)
    merged = 0
    while alive.sum() > room:
        c = d * np.minimum(cnt[:, None], cnt[None])
        a, b = np.unravel_index(c.argmin(), c.shape)
        if cnt[a] > cnt[b]:
            a, b = b, a
        to[to == a] = b
        cnt[b] += cnt[a]
        alive[a] = False
        d[a], d[:, a] = np.inf, np.inf
        merged += 1
    ids = {int(p): i for i, p in enumerate(np.flatnonzero(alive))}
    m = np.array([ids[int(to[i])] for i in inv])
    return [pats[p].reshape(8, 8) for p in ids], m[len(keep):].reshape(h // 8, w // 8), m[:len(keep)], merged


def attributes(pick):
    """Cuadros de 16x16 (alto x ancho, alto multiplo de 2) -> bytes de atributos."""
    b = pick.reshape(pick.shape[0] // 2, 2, pick.shape[1] // 2, 2)
    return (b[:, 0, :, 0] | b[:, 0, :, 1] << 2 | b[:, 1, :, 0] << 4 | b[:, 1, :, 1] << 6)
