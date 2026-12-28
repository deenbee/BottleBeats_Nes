"""Genera los graficos (CHR, 8 KB): fuente en 3 colores, celdas de la grilla y sprites.

Colores de fondo: 0 negro, 1 gris, 2 rojo, 3 blanco.
"""
# Fuente 5x7 por columnas (bit 0 = arriba), ASCII 32..95
F = """0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00
14083E0814 08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31
1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414
0041221408 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E41495A3A
7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E
7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 007F414100
0204081020 0041417F00 0402010204 4040404040""".split()

# Tiles especiales de fondo (desde 192)
T_OFF, T_OFFB, T_ON, T_ACC, T_DIM, T_NOTE, T_LINE = 192, 194, 196, 198, 200, 202, 204


def glyph(h, color):
    cols = [int(h[i:i + 2], 16) for i in range(0, 10, 2)]
    px = [[0] * 8 for _ in range(8)]
    for x, c in enumerate(cols):
        for y in range(7):
            if c >> y & 1:
                px[y][x + 1] = color
                px[y][x + 2] = color          # negrita, como la fuente de la app
    # la negrita no debe tapar los huecos de letras cerradas de 1 pixel
    for y in range(7):
        for x in range(1, 4):
            a, b, c = (cols[x - 1] >> y & 1), (cols[x] >> y & 1), (cols[x + 1] >> y & 1)
            if a and not b and c:
                px[y][x + 1] = 0
    return px


def art(rows, m=" .ox"):
    rows = [r.ljust(8) for r in rows] + [" " * 8] * (8 - len(rows))
    return [[m.index(c) for c in r] for r in rows]


def cell(kind):
    """Celda de 8x16 (dos tiles): alto y bajo."""
    p = [[0] * 8 for _ in range(16)]
    for y in range(1, 15):
        for x in range(7):
            edge = y in (1, 14) or x in (0, 6)
            if kind == "off":
                v = 1
            elif kind == "offb":
                v = 1 if edge or (x + y) % 2 else 0
            elif kind == "on":
                v = 2
            elif kind == "acc":
                v = 3 if 5 <= y <= 10 and 2 <= x <= 4 else 2
            elif kind == "note":
                v = 3 if y in (1, 2, 3) else 2
            else:
                v = 1 if (6 <= y <= 8 and 2 <= x <= 4) else 0
            p[y][x] = v
    return [p[:8], p[8:]]


def enc(px):
    lo = [sum((px[y][x] & 1) << (7 - x) for x in range(8)) for y in range(8)]
    hi = [sum((px[y][x] >> 1 & 1) << (7 - x) for x in range(8)) for y in range(8)]
    return bytes(lo + hi)


def build(extra=()):
    """extra: tiles de sprites que van despues de los del juego. Devuelve (CHR, numero del primero)."""
    bg = []
    for color in (3, 1, 2):                       # blanco, gris, rojo
        bg += [glyph(h, color) for h in F]
    for i in (0, 64, 128):                        # el espacio lleva los puntos del fondo de las pestanas
        bg[i] = [[1 if (x, y) in ((1, 1), (5, 5)) else 0 for x in range(8)] for y in range(8)]
    for k in ("off", "offb", "on", "acc", "dim", "note"):
        bg += cell(k)
    bg.append([[0] * 8] * 3 + [[1] * 8] + [[0] * 8] * 4)          # linea
    bar = lambda c: [[0] * 8] + [[c] * 6 + [0, 0]] * 6 + [[0] * 8]
    bg += [bar(1), bar(2), bar(3)]                                            # 205 vumetro: apagado, encendido, pico
    rail = [[0] * 8] * 3 + [[1] * 8] + [[0] * 8] * 4
    knob = [[0] * 8] + [[0, 3, 3, 3, 3, 3, 0, 0]] * 5 + [[0] * 8] * 2
    bg += [rail, knob]                                                        # 208 fader
    key = lambda c, w: [[c] * w + [0] * (8 - w)] * 7 + [[0] * 8]
    grid = lambda f: [[1 if x < 7 and y < 7 and f(x, y) else 0 for x in range(8)] for y in range(8)]
    bg += [key(3, 7), key(1, 4)]                                              # 210 piano roll: teclas
    bg += [grid(lambda x, y: 1), grid(lambda x, y: (x + y) % 2 == 0),         # 212 celda y celda del otro grupo; filas de teclas negras
           grid(lambda x, y: (x + y) % 2 == 0 and y % 2), grid(lambda x, y: x % 3 == 1 and y % 3 == 1)]
    note = [[2] * 7 + [0] for _ in range(7)] + [[0] * 8]
    note[1][1:3] = note[2][1:3] = [3, 3]
    bg += [note, [[0] * 8] * 2 + [[2] * 8] * 3 + [[0] * 8] * 3, grid(lambda x, y: x == 3 and y == 3)]     # 216 nota, cola y fuera del patron
    sp = [
        art([]),
        art(["xxxxxxxx", "x      x", "x      x", "x      x", "x      x", "x      x", "x      x", "x      x"]),   # 1 cursor alto
        art(["x      x", "x      x", "x      x", "x      x", "x      x", "x      x", "x      x", "xxxxxxxx"]),   # 2 cursor bajo
        art(["", "", "", "", "", "", "", "xxxxxxxx"]),                                                        # 3 subrayado
        art(["", "", "", "", "xxxxxxx", "xxxxxxx", "xxxxxxx"]),                                                     # 4 cabezal
        art(["xx", "xxxx", "xxxxxx", "xxxxxxx", "xxxxxx", "xxxx", "xx"]),                                       # 5 flecha
        art(["", "", "  xxx", " xxxxx", " xxxxx", " xxxxx", "  xxx"]),                                        # 6 led
        art(["  xxxx", "  xxxx", "   oo", "   oo", "   oo", "  o..o", " o....o", " o.xo.o"]),                 # 7 botella alto
        art([" ox.o.o", " ox.o.o", " oxxx.o", " oxxx.o", " ox.o.o", " o.o..o", " o....o", " oooooo"]),        # 8 botella bajo
        art(["   oo", "   xx", "   xx", "   xx", "   xx", "   xx", "  xxxx", " xxxxxx"]),                  # 9 vino
        art([" xoxxxx", " xoxxxx", " oooooo", " oooooo", " xoxxxx", " xoxxxx", " xxxxxx", " xxxxxx"]),
        art(["", "", "", "   oo", "   oo", "  oooo", "   oo", "   oo"]),                                        # 11 pocion
        art(["  o..o", " o....o", "o.oo...o", "o.o....o", "o......o", "o......o", " o....o", "  oooo"]),
        art(["", "  oooo", "   ..", "   ..", "  ....", " ......", " .o..o.", " ..oo.."]),                     # 13 hielo
        art([" ..oo..", " .o..o.", " ......", " .o..o.", " ..oo..", " ..oo..", " .o..o.", "  ...."]),
        art(["", "", "   oo", "   ..", "  ....", " ......", "......oo", "......o"]),                            # 15 jarra
        art(["......o", "xxxxxxoo", "xxxxxx", "......", "......", "......", "......", " ...."]),
        art(["   oo", "   oo", "   xx", "   xx", "   xx", "  xxxx", " xoxxxx", " xoxxxx"]),                      # 17 oro
        art([" xoxxxx", " xxxxxx", " xoooox", " xoooox", " xxxxxx", " xxxxxx", " xxxxxx", "  xxxx"]),
        art(["     x", "    x", "   o", "   oo", "   oo", "   oo", "  oooo", " o    o"]),                        # 19 bomba
        art(["o      o", "o x  x o", "o x  x o", "o      o", "o  oo  o", "o o  o o", " o    o", "  oooo"]),
        art(["", "", "", "", "   xxxxx", "  xxxxxx", " xxxxxxx", " xxxxxxx"]),                                  # 21 canon
        art(["  oooo", "  oooo", "  xxxx", " xxxxxx", "xxxxxxxx", "xxxxxxxx", "xxxxxxxx", "xxxxxxxx"]),
        art(["", "", "", "", "xxxxx", "xxxxxx", "xxxxxxx", "xxxxxxx"]),
        art(["   oo", "   oo", "   xx", "   xx", "   xx", "   xx"]),                                             # 24 disparo
        art(["", "", "   xx", "  xoo", "   xo"]),                                                                  # 25 chispa
    ]
    sp.append(art(["xxxxxxxx"] + ["x      x"] * 6 + ["xxxxxxxx"]))                                          # 26 cursor de 8x8
    base = len(sp)
    sp += extra
    assert len(bg) <= 256 and len(sp) <= 256, (len(bg), len(sp))
    blank = [[0] * 8] * 8
    bg += [blank] * (256 - len(bg))
    sp += [blank] * (256 - len(sp))
    return b"".join(enc(t) for t in bg + sp), base
