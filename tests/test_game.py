"""Prueba el juego de botellas: reglas (forzando el estado en memoria), partida con piloto automatico y carga de CPU."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import SYM, Nes, forget


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def game():
    return Nes().press("S+L").wait(25).press("A").wait(25)          # menu: Bottle Shooter


def rules():
    # sin musica no hay botellas; con musica caen
    n = game().read("scr", "scr").wait(120).read("quieto", "b_k", 8).press("T").wait(240)
    n.read("caen", "b_k", 8).read("play", "play").run()
    m = n.mem
    check("pestana GAME", m["scr"][0], 5)
    check("sin musica no caen", sum(m["quieto"]), 0)
    check("con musica caen", (any(m["caen"]), m["play"][0]), (True, 2))

    # cada tipo: puntos, poderes, vidas. Se coloca una botella justo sobre el canon y se dispara
    pts = {1: 1, 2: 2, 3: 3, 4: 2, 6: 10, 7: 0}
    n = game()
    for k in pts:
        n.poke("b_x", [124]).poke("b_yh", [150]).poke("b_hp", [1]).poke("b_k", [k]).poke("g_combo", [0])
        n.poke("g_sclo", [0]).poke("g_triple", [0]).poke("g_slow", [0]).press("A").wait(20)
        for v in ("b_k", "g_sclo", "g_combo", "g_triple", "g_slow", "g_lives"):
            n.read(f"{v}{k}", v)
    n.run()
    g = lambda v, k: n.mem[f"{v}{k}"][0]
    check("todas se rompen", [g("b_k", k) for k in pts], [0] * 6)
    check("puntos", {k: g("g_sclo", k) for k in pts}, pts)
    check("la pocion da tiro triple", [k for k in pts if g("g_triple", k)], [3])
    check("el hielo frena", [k for k in pts if g("g_slow", k)], [4])
    check("solo la bomba quita vida", [g("g_lives", k) for k in pts], [3, 3, 3, 3, 3, 2])
    check("combo", [g("g_combo", k) for k in pts], [1, 1, 1, 1, 1, 0])

    # jarra de 3 golpes, multiplicador x8, botella perdida, fin de partida, record y reinicio
    n = game().poke("b_x", [124]).poke("b_yh", [140]).poke("b_hp", [3]).poke("b_k", [5])
    n.press("A").wait(14).read("j1", "b_hp").press("A").wait(14).press("A").wait(14).read("j3", "b_k").read("jp", "g_sclo")
    n.poke("g_combo", [40]).poke("b_x", [124]).poke("b_yh", [150]).poke("b_hp", [1]).poke("b_k", [6]).press("A").wait(20)
    n.read("x8", "g_mult").read("p8", "g_sclo").read("niv", "g_level")
    n.poke("b_yh", [198]).poke("b_k", [1]).wait(8).read("perd", "g_combo").read("v", "g_lives")
    n.poke("g_lives", [1]).poke("b_x", [124]).poke("b_yh", [150]).poke("b_hp", [1]).poke("b_k", [7]).press("A").wait(20)
    n.read("fin", "g_over").read("rec", "g_best", 2).read("nuevo", "g_new").wait(50).press("A").wait(5)
    n.read("re", "g_over").read("rev", "g_lives").read("res", "g_sclo", 2).run(save="record")
    m = n.mem
    check("jarra de 3 golpes", (m["j1"][0], m["j3"][0], m["jp"][0]), (2, 0, 5))
    check("multiplicador x8", (m["x8"][0], m["p8"][0]), (8, 85))
    check("sube de nivel", m["niv"][0], 2)
    check("botella perdida corta el combo sin quitar vida", (m["perd"][0], m["v"][0]), (0, 3))
    check("fin y record", (m["fin"][0], m["rec"][0], m["nuevo"][0]), (1, 85, 1))
    check("reinicio", (m["re"][0], m["rev"][0], sum(m["res"])), (0, 3, 0))
    # el record sobrevive a apagar y a cargar otra demo
    n = Nes().press("S+L").wait(20).press("S+L").wait(20).press("D", "A", "A").wait(20)
    n.press("S+R").wait(20).press("A").wait(20).read("rec", "g_best", 2).read("bpm", "s_bpm").run(save="record")
    forget("record")
    check("record guardado", (n.mem["rec"][0], n.mem["bpm"][0]), (85, 174))


def load(shots=None):
    # nivel maximo, tiro triple y la demo mas cargada: el bucle principal no debe perder cuadros
    n = Nes().press("S+L").wait(20).press("S+L").wait(20).press(*["D"] * 7, "A", "A").wait(20).press("S+R").wait(25).press("A").wait(25)
    n.press("T").poke("a_pos", [4]).key("A")
    n.read("f0", "frame")
    n.miss(True)
    for i in range(30):
        n.poke("g_level", [10]).poke("g_triple", [150]).poke("g_lives", [9]).key("A" + "LR"[i % 2]).wait(28)
        n.read(f"c{i}", "b_k", 8)
        if shots and i in (6, 17):
            n.shot(os.path.join(shots, f"game{i}.png"))
    n.miss(False).read("sc", "g_sclo", 2).read("play", "play").run()
    busy = max(sum(1 for v in n.mem[f"c{i}"] if v) for i in range(30))
    print(f"max botellas {busy}, puntos {int.from_bytes(n.mem['sc'], 'little') * 10}, "
          f"cuadros perdidos {n.missed} de 900, vblank {n.late}")
    assert busy >= 6 and n.mem["play"][0] == 2 and int.from_bytes(n.mem["sc"], "little") > 0
    assert n.missed <= 9 and n.late[0] == 0
    print("ok carga maxima")


if __name__ == "__main__":
    (load if sys.argv[1:2] == ["carga"] else rules)(*sys.argv[2:])
