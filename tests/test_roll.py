"""Pestana ROL: vista, poner notas, OFF, vacio, instrumento, cambio de pista y de patron, y carga."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import SYM, Nes

P = SYM["s_pat"]


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def rol():
    return Nes().press("S+R").wait(20).press("S+R").wait(30)


# Techno, SYN1: la primera nota es C-3 (celda 14)
n = rol().read("scr", "scr").press("B+R").wait(20).read("trk", "rl_trk").read("pit", "rl_pit", 3).read("top", "rl_top")
n.press("U", "A").read("sube", P + 80, 48).press("A").read("off", P + 80, 1).press("A").read("vac", P + 80, 48).press("A").read("pone", P + 80, 48)
n.press("B+U").read("ins", P + 96, 1).read("ult", "last_inst", 3).press("L", "A").wait(3).read("p16", P + 95, 1).read("cx", "curx", 8)
n.press("S+A").read("mute", "mute_m").press("S+A")
n.key("U").wait(420).key("").wait(5).read("alto", "rl_pit", 3).read("talto", "rl_top").key("D").wait(620).key("").wait(5).read("bajo", "rl_pit", 3).read("tbajo", "rl_top")
n.press("B+R", "B+R").read("trk0", "rl_trk").press("B+L").read("trk2", "rl_trk").run()
m = n.mem
check("pestana y pista", (m["scr"][0], m["trk"][0], m["pit"][1]), (7, 1, 12))
assert m["top"][0] - 19 <= 12 <= m["top"][0], m["top"]
check("cambiar la nota conserva instrumento y efecto", (m["sube"][0], m["sube"][16], m["sube"][32]), (15, 0x61, 0))
check("OFF, vacio y nota", (m["off"][0], m["vac"][0], m["pone"][0]), (1, 0, 15))
check("instrumento", (m["ins"][0], m["ult"][1]), (m["pone"][16] + 1, m["pone"][16] + 1))
check("el paso da la vuelta", (m["cx"][7], m["p16"][0]), (15, 15))
check("mute de la pista", m["mute"][0], 2)
check("limites", (m["alto"][1], m["talto"][0], m["bajo"][1], m["tbajo"][0]), (59, 59, 0, 19))
check("pistas en circulo", (m["trk0"][0], m["trk2"][0]), (0, 2))

# sonando la demo mas cargada, con el cambio de patron de la cancion
n = Nes().press("S+L").wait(20).press("S+L").wait(20).press(*["D"] * 7, "A", "A").wait(30)
n.press("S+L").wait(20).press("T").wait(10).press("S+L").wait(15).press("S+L").wait(15).press("S+L").wait(15).press("S+L").wait(40).read("scr", "scr").miss(True).wait(900).miss(False)
n.read("play", "play").run()
check("ROL con la cancion sonando", (n.mem["scr"][0], n.mem["play"][0]), (7, 2))
print("   cuadros perdidos", n.missed, "vblank", n.late)
assert n.missed <= 9 and n.late[0] == 0
print("ok carga")
