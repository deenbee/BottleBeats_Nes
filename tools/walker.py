"""Los que cruzan los cuartos de Bottle Shooter, de a uno y por turno: el de rastas y auriculares, con la panza fuera
de la remera; una chica de pollera y auriculares; un hombre que pasea al perro; un nene corriendo, y tres con su
boombox: un ninja, un luchador enmascarado y una karateca.

24x48 puntos, van hacia la derecha: el cuerpo (24x32) y dos posiciones de piernas (24x16). El perro, 24x16 mas adelante.
"""
import sys

import numpy as np

from nescolor import RGB, dist

# colores del dibujo original, de Master System: convert() los pasa a las paletas de la NES. La piel es el 10
OUT, HAIR, SHIRT, PANTS, PHONE, SHOE, SKIN = 5, 9, 11, 13, 14, 15, 10
COLORS = [{OUT: (0, 0, 0), HAIR: (1, 1, 0), SHIRT: (1, 1, 2), PANTS: (0, 1, 1), PHONE: (2, 2, 2), SHOE: (1, 1, 1)},
          {OUT: (0, 0, 0), HAIR: (1, 0, 0), SHIRT: (2, 1, 1), PANTS: (1, 0, 1), PHONE: (2, 2, 2), SHOE: (1, 1, 1)},
          {OUT: (0, 0, 0), HAIR: (1, 1, 1), SHIRT: (0, 1, 1), PANTS: (1, 0, 0), PHONE: (2, 2, 1), SHOE: (1, 1, 0)},
          {OUT: (0, 0, 0), HAIR: (1, 0, 0), SHIRT: (2, 2, 1), PANTS: (0, 1, 1), PHONE: (1, 1, 2), SHOE: (2, 2, 2)},
          {OUT: (0, 0, 0), HAIR: (2, 0, 0), SHIRT: (0, 0, 1), PANTS: (0, 1, 1), PHONE: (2, 2, 2), SHOE: (1, 1, 1)},
          {OUT: (0, 0, 0), HAIR: (0, 1, 2), SHIRT: (2, 2, 0), PANTS: (1, 0, 1), PHONE: (2, 2, 2), SHOE: (1, 1, 1)},
          {OUT: (0, 0, 0), HAIR: (1, 0, 0), SHIRT: (2, 2, 2), PANTS: (2, 0, 0), PHONE: (1, 2, 2), SHOE: (1, 1, 1)}]
Y, X = np.mgrid[0:48, 0:24]


def oval(x, y, rx, ry):
    return ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1


def line(x0, y0, x1, y1, r):
    t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
    return (X - x0 - t * (x1 - x0)) ** 2 + (Y - y0 - t * (y1 - y0)) ** 2 <= r * r


def outline(p):
    m = p > 0
    q = np.pad(m, 1)
    near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
    p[near & ~m] = OUT
    return p


def body():
    p = np.zeros((48, 24), int)
    p[oval(10.5, 24, 8, 8)] = SHIRT
    p[oval(13.5, 26, 9, 5.4) & (Y >= 24)] = OUT                             # panza, con su borde y el de la remera
    p[oval(13.5, 25.6, 8.4, 5) & (Y >= 25)] = SKIN
    p[27:29, 19] = OUT                                                      # ombligo
    for x, y in ((9, 22), (5.5, 23), (2, 20)):                              # rastas sobre la espalda, de a una
        p[line(9, 5, x, y, 2.1)] = OUT
        p[line(9, 5, x, y, 1.1)] = HAIR
    for y in (12, 15, 18):
        p[y, 2:10] = np.where(p[y, 2:10] == HAIR, OUT, p[y, 2:10])
    p[oval(12.5, 9.5, 5.6, 6)] = SKIN
    p[oval(11, 6.5, 6.6, 5) & ((Y < 6) | (X < 10))] = HAIR
    for x, y in ((7, 5), (9, 3), (12, 3), (15, 4), (6, 9), (8, 11), (11, 5), (14, 5)):
        p[y, x] = OUT
    p[8:10, 16] = OUT                                                       # ojo
    p[13, 15:18] = OUT                                                      # boca
    p[10:12, 18] = SKIN
    p[line(10, 2, 13, 1, .9) | line(8, 4, 10, 2, .9) | line(8, 4, 9, 8, .9)] = PHONE   # vincha
    p[oval(10, 10, 2.8, 3.2)] = PHONE
    p[oval(10, 10, 1.2, 1.6)] = OUT
    p[line(11, 20, 11, 26, 2.7)] = OUT                                        # brazo
    p[line(11, 20, 11, 23, 1.8)] = SHIRT
    p[line(11, 25, 13, 28, 1.6)] = SKIN
    p[31:] = 0
    return outline(p)[:32]


def legs(step):
    p = np.zeros((48, 24), int)
    if step:
        p[line(10, 31, 6, 42, 2.8)] = PANTS
        p[line(13, 31, 17, 42, 2.8)] = PANTS
        p[line(4, 45, 8, 45, 1.3)] = SHOE
        p[line(16, 45, 21, 45, 1.3)] = SHOE
    else:
        p[line(11, 31, 11, 42, 3.8)] = PANTS
        p[line(10, 45, 15, 45, 1.3)] = SHOE
        p[36:43, 12] = OUT
    p[:32] = 0
    q = outline(p)
    return q[32:]


def head(p, x, y, hair):
    """Cabeza de perfil, con ojo y boca."""
    p[oval(x, y, 4.6, 5.2)] = SKIN
    p[y:y + 2, x + 4:x + 6] = SKIN
    p[hair & oval(x - .5, y - 1, 5.6, 5.6)] = HAIR
    p[y - 1:y + 1, x + 3] = OUT
    p[y + 3, x + 2:x + 5] = OUT


def girl_body():
    p = np.zeros((48, 24), int)
    p[line(8, 9, 5, 21, 2.6)] = HAIR                                        # pelo largo
    p[line(7, 12, 6, 21, .5)] = OUT
    head(p, 11, 9, (Y < 6) | (X < 9))
    p[line(8, 3, 13, 3, .9) | line(8, 3, 8, 8, .8)] = PHONE
    p[oval(8.5, 9.5, 2.3, 2.8)] = PHONE
    p[oval(8.5, 9.5, .9, 1.2)] = OUT
    p[(Y >= 16) & (Y < 26) & (abs(X - 11) <= 3.6 - (Y > 21) * .8)] = SHIRT
    p[(Y >= 25) & (Y < 32) & (abs(X - 11) <= 3 + (Y - 25) * .75)] = PANTS   # pollera
    p[25, 8:15] = OUT
    p[line(10, 18, 11, 23, 1.9)] = OUT
    p[line(10, 18, 10.5, 21, 1.1)] = SHIRT
    p[line(10.5, 23, 15, 25, 1.1)] = SKIN
    return outline(p)[:32]


def girl_legs(step):
    p = np.zeros((48, 24), int)
    for a, b in (((9, 5), (13, 17)) if step else ((11, 11),)):
        p[line(a, 34, b, 43, 1.5)] = SKIN
        p[line(b, 45, b + 3, 45, 1.2)] = SHOE
    p[(Y < 36) & (abs(X - 11) <= 3 + (Y - 25) * .75)] = PANTS
    p[33:36, 11] = OUT
    p[:32] = 0
    return outline(p)[32:]


def man_body():
    p = np.zeros((48, 24), int)
    head(p, 11, 9, (Y < 6) | (X < 8))
    p[line(7, 4, 15, 4, 1.7)] = SHIRT                                       # gorra
    p[5, 14:20] = SHIRT
    p[oval(8, 9.5, 1.1, 1.6)] = SKIN
    p[oval(12.5, 12.5, 3, 2) & (Y > 12)] = HAIR                             # barba
    p[(Y >= 16) & (Y < 32) & (abs(X - 10.5) <= 4.8)] = SHIRT
    p[17:32, 14] = OUT
    p[line(10, 19, 13, 25, 2.2)] = OUT
    p[line(10, 19, 12, 23, 1.4)] = SHIRT
    p[line(13, 25, 18, 25, 1.3)] = SKIN
    p[line(19, 26, 23, 31, .6)] = PHONE                                     # correa
    q = outline(p)
    q[line(19, 26, 23, 31, .6)] = PHONE
    return q[:32]


def dog(step):
    p = np.zeros((48, 24), int)
    p[line(6, 38, 13, 38, 2.9)] = PHONE
    p[line(14, 37, 17, 34, 2)] = PHONE
    p[oval(18, 34, 3, 2.6) | line(19, 35, 22, 35, 1)] = PHONE
    p[line(3, 37, 1, 33, .8)] = PHONE                                       # cola
    p[line(16, 33, 15, 36, .9)] = SHOE                                      # oreja
    p[oval(8, 37, 2.6, 1.8)] = SHOE                                         # mancha
    for a, b in (((5, 3), (7, 8), (13, 11), (14, 17)) if step else ((5, 5), (7, 8), (13, 12), (14, 14))):
        p[line(a, 40, b, 45, .9)] = PHONE
    p[33, 19] = p[34, 22] = OUT
    p[:32] = 0
    q = outline(p)
    q[line(0, 32, 14, 35, .6) & (q == 0)] = PHONE                           # sigue la correa
    return q[32:]


def kid_body():
    p = np.zeros((48, 24), int)
    head(p, 12, 19, (Y < 17) | (X < 9))
    p[oval(11, 15.5, 6, 3.6) & (Y < 17)] = PHONE                            # gorra con visera
    p[16, 13:20] = PHONE
    p[(Y >= 25) & (Y < 32) & (abs(X - 10 - (31 - Y) * .2) <= 3.6)] = SHIRT
    p[(Y == 28) & (p == SHIRT)] = PHONE
    p[line(10, 27, 6, 29, 1.2) | line(13, 27, 17, 29, 1.2)] = SKIN          # brazos de corredor
    p[line(17, 29, 18, 26, 1)] = SKIN
    return outline(p)[:32]


def kid_legs(step):
    p = np.zeros((48, 24), int)
    if step:
        p[line(9, 34, 5, 38, 1.7) | line(12, 34, 16, 38, 1.7)] = PANTS
        p[line(5, 39, 2, 41, 1.1) | line(16, 39, 18, 43, 1.1)] = SKIN
        p[line(1, 40, 1, 43, 1.1) | line(18, 45, 21, 45, 1.2)] = SHOE
    else:
        p[line(10, 34, 11, 38, 2.6)] = PANTS
        p[line(11, 39, 10, 43, 1.2)] = SKIN
        p[line(10, 45, 13, 45, 1.2)] = SHOE
    p[(Y < 35) & (abs(X - 10) <= 3.4)] = PANTS
    p[:32] = 0
    return outline(p)[32:]


def boombox(p, x, y):
    """Radio de 14x9 con dos parlantes, casetera y manija."""
    p[y - 4, x + 2:x + 12] = p[y - 4:y, x + 2] = p[y - 4:y, x + 11] = OUT
    p[y - 1:y + 10, x - 1:x + 15] = OUT
    p[y:y + 9, x:x + 14] = PHONE
    for cx in (x + 2.5, x + 10.5):
        p[oval(cx, y + 5, 2.1, 2.6)] = OUT
        p[oval(cx, y + 5, .8, 1.1)] = SHOE
    p[y + 1, x + 1:x + 13] = SHOE
    p[y + 4:y + 6, x + 6:x + 8] = OUT


def ninja_body():
    p = np.zeros((48, 24), int)
    p[(Y >= 16) & (Y < 32) & (abs(X - 13) <= 5.2 - (Y > 22) * .8)] = SHIRT
    p[line(11, 17, 17, 28, .7)] = PANTS                                     # solapa y cinturon
    p[27:29, 9:18] = HAIR
    p[oval(15, 9, 5, 5.6)] = SHIRT                                          # capucha con la ranura de los ojos
    p[8:11, 14:20] = SKIN
    p[9, 17] = OUT
    p[5:7, 10:20] = HAIR                                                    # vincha
    p[line(16, 20, 19, 25, 1.7) | line(19, 25, 21, 21, 1.4)] = PANTS        # brazos
    p[line(9, 21, 7, 20, 1.6)] = PANTS
    p[line(21, 20, 21, 19, 1)] = SKIN
    q = outline(p)
    boombox(q, 1, 10)                                                       # al hombro
    q[18:21, 5:8] = SKIN
    return q[:32]


def ninja_legs(step):
    p = np.zeros((48, 24), int)
    for a, b in (((11, 7), (15, 18)) if step else ((13, 13),)):
        p[line(a, 32, b, 42, 2.6 if step else 3.2)] = SHIRT
        p[line(b - 1, 39, b + 1, 39, 1.6)] = SHOE                           # vendas
        p[line(b, 45, b + 3, 45, 1.2)] = PANTS
    p[:32] = 0
    return outline(p)[32:]


def wrestler_body():
    p = np.zeros((48, 24), int)
    p[line(8, 17, 4, 30, 2.6) | line(8, 17, 7, 30, 2.4)] = HAIR             # capa
    p[oval(13, 21, 7, 6.4)] = SKIN                                          # torso ancho
    p[(Y >= 24) & (Y < 30) & (abs(X - 13) <= 4.6)] = SKIN
    p[21, 12:19] = OUT
    p[25:28, 14] = OUT
    p[29:32, 8:19] = PANTS
    p[28:30, 8:19] = SHIRT                                                  # cinturon de campeon
    p[27:31, 13:17] = SHIRT
    p[oval(15, 9, 5, 5.6)] = HAIR                                           # mascara
    p[line(14, 3, 14, 8, .9)] = SHIRT
    p[oval(17.5, 8.5, 2, 1.7)] = SHIRT
    p[8:10, 17:19] = OUT
    p[12:14, 17:20] = SKIN
    p[13, 17:20] = OUT
    p[line(17, 19, 20, 25, 2.1) | line(20, 25, 22, 22, 1.6)] = SKIN
    p[line(8, 21, 6, 19, 1.8)] = SKIN
    q = outline(p)
    boombox(q, 1, 9)
    q[17:20, 5:8] = SKIN
    return q[:32]


def wrestler_legs(step):
    p = np.zeros((48, 24), int)
    for a, b in (((11, 7), (15, 18)) if step else ((13, 13),)):
        p[line(a, 33, b, 39, 2.5 if step else 3.4)] = SKIN
        p[line(b, 40, b, 43, 2)] = HAIR                                     # botas
        p[line(b, 45, b + 3, 45, 1.3)] = HAIR
    p[(Y < 35) & (abs(X - 13) <= 5)] = PANTS
    p[:32] = 0
    return outline(p)[32:]


def karate_body():
    p = np.zeros((48, 24), int)
    p[line(8, 7, 3, 17, 1.8)] = HAIR                                        # cola de caballo
    head(p, 11, 9, (Y < 6) | (X < 8))
    p[5:7, 6:16] = PANTS                                                    # vincha
    p[(Y >= 16) & (Y < 32) & (abs(X - 11) <= 4.6 + (Y > 27) * .8)] = SHIRT
    p[line(9, 16, 13, 24, .5) | line(14, 16, 11, 23, .5)] = OUT
    p[25:27, 6:17] = OUT                                                    # cinturon negro
    p[line(12, 26, 13, 30, .7)] = OUT
    q = outline(p)
    boombox(q, 9, 23)                                                       # colgado de la mano
    q[line(9, 18, 14, 20, 2.3)] = OUT
    q[line(9, 18, 14, 20, 1.6)] = SHIRT
    q[19:21, 15:18] = SKIN
    return q[:32]


def karate_legs(step):
    p = np.zeros((48, 24), int)
    for a, b in (((9, 6), (13, 16)) if step else ((11, 11),)):
        p[line(a, 32, b, 41, 2.8 if step else 3.5)] = SHIRT
        p[line(b, 45, b + 3, 45, 1.2) | line(b, 43, b, 45, .9)] = SKIN      # descalza
    p[:32] = 0
    return outline(p)[32:]


# cuerpo, piernas y perro; velocidad en medios puntos por cuadro
CAST = [((body(), legs(1), legs(0)), 1), ((girl_body(), girl_legs(1), girl_legs(0)), 1),
        ((man_body(), legs(1), legs(0), dog(1), dog(0)), 1), ((kid_body(), kid_legs(1), kid_legs(0)), 2),
        ((ninja_body(), ninja_legs(1), ninja_legs(0)), 1), ((wrestler_body(), wrestler_legs(1), wrestler_legs(0)), 1),
        ((karate_body(), karate_legs(1), karate_legs(0)), 1)]
# paletas de sprites del juego (0 celeste, 1 rosa y amarillo, 2 verde, 3 marron y rojo); aca no hay negro: queda transparente
PALS = [(0x21, 0x30, 0x2A), (0x24, 0x30, 0x28), (0x2A, 0x1A, 0x30), (0x17, 0x30, 0x16)]


def convert(part, colors):
    """Tiles de una parte, con la paleta que mejor le queda a cada uno."""
    rgb = np.zeros((16, 3))
    rgb[SKIN] = 170, 85, 0
    for k, c in colors.items():
        rgb[k] = np.minimum(255, np.array(c) * 85 * 1.25)
    out = []
    for y in range(0, part.shape[0], 8):
        for x in range(0, 24, 8):
            t = part[y:y + 8, x:x + 8]
            solid = (t != 0) & (t != OUT)
            err = [dist(rgb[t[solid]], RGB[list(p)]) for p in PALS]
            k = min(range(4), key=lambda i: err[i].min(-1).sum()) if solid.any() else 0
            q = np.zeros((8, 8), int)
            if solid.any():
                q[solid] = err[k].argmin(-1) + 1
            out.append((q, k))
    return out


def build(base):
    """base: primer tile. Devuelve (tiles, paleta de cada uno, tabla de 3 bytes por personaje: primer tile, si lleva perro, velocidad)."""
    t, pal, tab = [], [], []
    for (parts, speed), colors in zip(CAST, COLORS):
        tab += [base + len(t), len(parts) > 3, speed]
        for part in parts:
            for q, k in convert(part, colors):
                t.append(q.tolist())
                pal.append(k)
    return t, pal, tab


if __name__ == "__main__":                      # vista: python tools/walker.py vista.png
    from PIL import Image
    view = []
    for (parts, _), colors in zip(CAST, COLORS):
        def img(part):
            v = [np.vstack([[(35, 30, 60)], RGB[list(PALS[k])]])[q] for q, k in convert(part, colors)]
            return np.vstack([np.hstack(v[i:i + 3]) for i in range(0, len(v), 3)])
        for f in (1, 2):
            im = np.vstack([img(parts[0]), img(parts[f])])
            if len(parts) > 3:
                im = np.hstack([im, np.vstack([np.full((32, 24, 3), (35, 30, 60)), img(parts[f + 2])])])
            view += [im, np.full((48, 3, 3), (35, 30, 60))]
    v = np.hstack(view).astype("u1")
    Image.fromarray(v).resize((v.shape[1] * 4, 192), 0).save(sys.argv[1])
