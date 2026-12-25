"""Prueba Bottle Racer. Sin argumentos: reglas. 'carga': cuadros perdidos y precision de la division de pantalla."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import Nes, forget


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def race(demo=0):
    n = Nes()
    if demo:
        n.press("S+L").wait(20).press("S+L").wait(20).press(*"D" * demo).press("A", "A").wait(20).press("S+R").wait(20)
        return n.press("D").wait(6).press("A").wait(20)
    return n.press("S+L").wait(25).press("D").wait(6).press("A").wait(20)


def put(n, kind, lane, z=900, slot=0):
    """Coloca un objeto a la distancia z del auto (que choca a unos 700)."""
    n.poke("rcam", [0, 0])
    for v, x in (("r_zl", z & 255), ("r_zh", z >> 8), ("r_lane", lane), ("r_done", 0), ("r_y", 254), ("r_k", kind)):
        n._add("{'w',%d,{%d}}" % (__import__("nes").SYM[v] + slot, x))
    return n


def rules():
    # manejo: acelera, frena, dobla y no se sale del limite
    n = race().read("modo", "rmode").key("A").wait(400)
    n.poke("r_c", [0]).poke("r_ct", [0]).poke("r_cd", [200]).poke("r_gap", [250]).poke("r_rgap", [250]).poke("r_k", [0] * 8)
    n.poke("r_px", [0]).poke("r_sp", [63]).wait(30).read("v", "r_sp").read("recto", "r_px")
    n.key("AR").wait(20).read("der", "r_px").poke("r_px", [0]).key("AL").wait(20).read("izq", "r_px")
    n.key("AR").wait(150).read("lim", "r_px").read("pasto", "r_sp").key("B").wait(120).read("freno", "r_sp").run()
    m = n.mem
    check("empieza la carrera", m["modo"][0], 1)
    check("velocidad maxima", m["v"][0], 63)
    check("recto no se desvia", m["recto"][0], 0)
    assert 30 <= m["der"][0] <= 45 and 211 <= m["izq"][0] <= 226, (m["der"], m["izq"])
    check("limite lateral", m["lim"][0], 88)
    assert m["pasto"][0] < 35, m["pasto"]
    check("freno", m["freno"][0], 0)

    # botellas: choque, esquivar, dorada; punto de control; fuerza de la curva
    n = race().key("A").wait(5)

    def scene(name, kind, lane):
        fr = 24 if kind > 4 else 9                        # los rivales se acercan mas despacio
        n.poke("r_k", [0] * 8).poke("r_gap", [250]).poke("r_rgap", [250]).poke("r_c", [0]).poke("r_ct", [0]).poke("r_cd", [200])
        n.poke("r_px", [0]).poke("r_sp", [60]).poke("r_inv", [0]).poke("r_turbo", [0])
        n.poke("r_sclo", [0]).poke("r_schi", [0]).poke("r_dist", [200, 1])
        put(n, kind, lane).wait(fr)
        for v in ("r_sp", "r_inv", "r_turbo", "r_sclo", "r_k"):
            n.read(name + v, v)

    scene("choque", 1, 2)
    scene("esquiva", 1, 0)
    scene("oro", 3, 2)
    scene("arbol", 4, 2)
    scene("rival", 5, 2)
    scene("parlante", 6, 2)
    scene("adelanta", 7, 0)
    n.poke("r_dist", [1, 0]).poke("r_time", [20]).poke("r_sclo", [0]).wait(8)
    n.read("etapa", "r_stage").read("tiempo", "r_time").read("pal", "palcur").read("pts", "r_sclo")
    n.poke("r_px", [0]).poke("r_sp", [63]).poke("r_c", [10]).poke("r_ct", [10]).poke("r_cd", [200]).wait(20).read("curva", "r_px")
    n.run()
    m = n.mem
    g = lambda s, v: m[s + v][0]
    assert g("choque", "r_sp") < 25 and g("choque", "r_inv") > 50, m
    check("choque rompe la botella y no da puntos", (g("choque", "r_k"), g("choque", "r_sclo")), (0, 0))
    check("esquivar da puntos sin frenar", (g("esquiva", "r_sclo") >= 1, g("esquiva", "r_inv"), g("esquiva", "r_sp") >= 60), (True, 0, True))
    check("la dorada da turbo y puntos", (g("oro", "r_turbo") > 100, g("oro", "r_sclo") >= 10, g("oro", "r_sp") > 63), (True, True, True))
    check("los arboles no chocan", g("arbol", "r_inv"), 0)
    for s in ("rival", "parlante"):
        check(f"chocar un {s} frena y no lo elimina", (g(s, "r_sp") <= 28, g(s, "r_inv") > 50, g(s, "r_k") > 4), (True, True, True))
    check("adelantar da 50 puntos", (g("adelanta", "r_sclo") >= 5, g("adelanta", "r_inv")), (True, 0))
    check("punto de control", (m["etapa"][0], m["tiempo"][0] in (61, 62), m["pal"][0], m["pts"][0] >= 50), (2, True, 2, True))
    assert 200 < m["curva"][0] < 250, m["curva"]
    print("ok la curva empuja hacia afuera")

    # fin, record, reinicio, menu, salida a otra pestana
    n = race().poke("r_sclo", [44]).poke("r_schi", [1]).poke("r_time", [1]).poke("r_fr", [3]).wait(30)
    n.read("fin", "g_mode").read("r0", "rmode").read("rec", "r_best", 2).read("nuevo", "r_new").wait(40)
    n.press("A").wait(20).read("otra", "rmode").read("cero", "r_schi").press("S+L").wait(30).read("scr", "scr").read("r1", "rmode")
    n.press("S+R").wait(30).read("menu", "g_mode").run(save="carrera")
    m = n.mem
    check("fin y record", (m["fin"][0], m["r0"][0], list(m["rec"]), m["nuevo"][0]), (3, 0, [44, 1], 1))
    check("correr otra vez", (m["otra"][0], m["cero"][0]), (1, 0))
    check("Select + izquierda sale a DEMO", (m["scr"][0], m["r1"][0]), (4, 0))
    check("al volver aparece el menu", m["menu"][0], 0)
    n = Nes().wait(30).read("rec", "r_best", 2).run(save="carrera")
    forget("carrera")
    check("el record queda guardado", list(n.mem["rec"]), [44, 1])


def load():
    n = race(int(sys.argv[2]) if len(sys.argv) > 2 else 0).key("A").wait(60).miss(True)
    for i in range(12):                                   # peor caso: 8 objetos grandes y curva maxima
        c = 15 if i % 2 else 241
        for s in range(8):
            put(n, (1, 2, 1, 2, 4, 4, 6, 5 + s % 3)[s], (0, 1, 3, 4, 5, 6, 1, 3)[s], 1100 + s * 40, s)
        n.poke("r_c", [c]).poke("r_ct", [c]).poke("r_time", [50]).poke("r_sp", [40]).key("AR" if i % 2 else "AL").wait(70)
    n.miss(False).run()
    frames, full, a, b = n.raster
    print(f"division: {full}/{frames} cuadros completos; escritura entre linea {a // 341} punto {a % 341} y linea {b // 341} punto {b % 341}; "
          f"video hasta linea {n.late[1]}, perdidos {n.missed}")
    print("linea maxima al empezar logica, sprites, tablas, division; cuadros tarde:", n.stages)
    check("cuadros perdidos", n.missed, 0)
    check("todos los cuadros con sus 52 tramos", frames - full <= 1, True)
    check("bloque de video dentro del vblank", n.late[0], 0)
    assert a // 341 == b // 341 and a % 341 >= 256 and b % 341 <= 320, "fuera del hblank"
    print("ok la escritura cae siempre en el hblank")


load() if "carga" in sys.argv else rules()
