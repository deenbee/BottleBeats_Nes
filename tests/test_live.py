"""Modo en vivo: lanzar patrones, silenciar, repetir pasos sin perder el compas, y salir."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import SYM, Nes


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def live():
    n = Nes()
    for _ in range(5):
        n.press("S+R").wait(20)
    return n


def follow(n, tag, frames):
    """Paso y patron que suenan en cada cuadro."""
    for i in range(frames):
        n.wait(1).read(f"{tag}{i}", "vis_step", 2)


def steps(m, tag, frames):
    out = []
    for i in range(frames):
        v = tuple(m[f"{tag}{i}"])
        if not out or out[-1] != v:
            out.append(v)
    return out


def launch():
    n = live().read("scr", "scr").press("R", "A").read("p", "play").read("v", "vis_pat").wait(20)          # parado: arranca ya en A2
    n.press("R", "A").read("q", "cur_pat").read("q0", "vis_pat").wait(150).read("q1", "vis_pat")           # tocando: A3 entra al terminar
    n.press("D", "D", "D", "D", "A").read("md", "mute_d").press("D", "A").read("mx", "mute_x").press("D", "A").read("mm", "mute_m")
    n.press("R").read("c0", "curx", 9).press("L").read("c1", "curx", 9).press("A").read("mm2", "mute_m").run()
    m = n.mem
    check("pestana LIV", m["scr"][0], 8)
    check("parado arranca en el patron", (m["p"][0], m["v"][0]), (1, 1))
    check("tocando espera a que termine", (m["q"][0], m["q0"][0], m["q1"][0]), (2, 1, 2))
    check("silencios", (m["md"][0], m["mx"][0], m["mm"][0]), (4, 4, 4))
    check("la fila de melodia tiene tres", (m["c0"][8], m["c1"][8]), (0, 2))
    check("el silencio se quita", m["mm2"][0], 0)


def repeat():
    """Con B vuelve sobre los ultimos pasos; al soltar sigue donde estaria sin haber repetido."""
    def go(k, hold):
        n = live().press(*["B+R"] * k).wait(10).press("A")
        follow(n, "a", 45)
        n.key(["B"] if hold else [])
        follow(n, "b", 90)
        n.key([])
        follow(n, "c", 100)
        return n.run().mem

    for k, size in ((0, 1), (1, 2), (2, 4), (3, 8)):
        m, ref = go(k, True), go(k, False)
        seen = [s for s, _ in steps(m, "b", 90)][1:]                       # el primero puede ser de antes de apretar
        base = min(seen)
        check(f"repite {size}", (len(set(seen)), base % size, max(seen) - base), (size, 0, size - 1))
        tail = [(m[f"c{i}"], ref[f"c{i}"]) for i in range(12, 100)]
        check(f"repite {size}: al soltar sigue en compas", all(a == b for a, b in tail), True)


def song():
    """Desde la cancion: lanzar un patron la deja. Y la repeticion no sale de LIV."""
    n = live().press("S+R").wait(20).press("T").wait(30).press("S+L").wait(20).read("p0", "play").press("R", "R", "R", "A").wait(4)
    n.read("p1", "play").wait(130).read("v", "vis_pat").press("S+L").wait(20).press("B").read("r", "rp_req").run()
    m = n.mem
    check("lanzar deja la cancion", (m["p0"][0], m["p1"][0], m["v"][0]), (2, 1, 3))
    check("en otra pestana B no repite", m["r"][0], 0)


part = sys.argv[1] if len(sys.argv) > 1 else ""
for f in (launch, repeat, song):
    if part in ("", f.__name__):
        f()
