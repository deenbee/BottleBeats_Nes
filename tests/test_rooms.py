"""Pantalla de inicio (termina sola o con un boton) y cuartos de Bottle Shooter: uno por nivel, los que cruzan y la salida."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import Nes

READY = 0x5A


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


# sola: a los 200 cuadros todavia esta, y despues entra a SEQ. El sonido no arranca
n = Nes(skip=False).wait(130).read("t", 0x0700).read("k", 0x0703).wait(190).read("scr", "scr").read("play", "play").press("T").wait(40).read("p2", "play").run()
m = n.mem
assert m["t"][0] > 100 and m["k"][0] > 20, (m["t"], m["k"])
check("termina sola", (m["scr"][0], m["play"][0], m["p2"][0], n.late[0]), (0, 0, 1, 0))
# Start la salta y no hace sonar la cancion
n = Nes(skip=False).press("T").wait(60).read("scr", "scr").read("play", "play").press("R").read("cx", "curx").run()
check("Start la salta y no cuenta", (n.mem["scr"][0], n.mem["play"][0], n.mem["cx"][0]), (0, 0, 1))

n = Nes().read("r0", "g_room").press("S+L").wait(20).read("menu", "g_room").press("A").wait(20).read("nivel1", "g_room").press("T").wait(10).miss(True)
for l in range(2, 11):
    n.poke("g_level", [l]).poke("g_lives", [9]).poke("g_over", [0]).wait(35).read(f"l{l}", "g_room")
n.poke("wk_who", [6]).poke("wk_x", [255, 1]).wait(6).read("who", "wk_who").read("x", "wk_x", 2).miss(False)
n.read_palette("pal").press("B").wait(20).read("sale", "g_room").read("mode", "g_mode").read_palette("pal0").run()
m = n.mem
check("sin cuarto fuera del juego", (m["r0"][0], m["menu"][0], m["sale"][0], m["mode"][0]), (255, 255, 255, 0))
check("un cuarto por nivel, en circulo", [m["nivel1"][0]] + [m[f"l{l}"][0] for l in range(2, 11)], [0, 1, 2, 3, 4, 5, 0, 1, 2, 3])
check("cruzan por turno", (m["who"][0], m["x"][1]), (0, 254))
check("la paleta cambia y vuelve", (list(m["pal"][:4]) == [15, 0, 0x16, 0x30], m["pal"][4:] != m["pal0"][4:], list(m["pal0"])),
      (True, True, [15, 12, 0x16, 0x30, 15, 12, 0x2A, 0x30, 15, 12, 0x28, 0x30, 15, 12, 0x21, 0x30]))
print("   cuadros perdidos", n.missed, "vblank", n.late)
assert n.late[0] == 0 and n.missed <= 30, "cada cambio de cuarto puede costar un par de cuadros"

# los que cruzan van en los dos sentidos: mismo recorrido, espejado, y el perro siempre adelante
n = Nes().press("S+L").wait(20).press("A").wait(30)
n.poke("wk_who", [2]).poke("wk_x", [160, 0]).poke("wk_dir", [0]).wait(2).read("der", 0x0200, 256).read("xd", "wk_x", 2)
n.poke("wk_x", [160, 0]).poke("wk_dir", [0x40]).wait(2).read("izq", 0x0200, 256).read("xi", "wk_x", 2)
for i in range(16):                                                 # al salir uno, el sentido del proximo es al azar
    n.poke("wk_x", [255, 1]).wait(5).read(f"d{i}", "wk_dir")
n.run()
m = n.mem
from nes import SYM


def people(oam):
    return sorted((oam[i + 3], oam[i], oam[i + 1], oam[i + 2]) for i in range(0, 256, 4) if oam[i] < 0xEF and oam[i + 1] >= SYM["WK_TILE"])


a, b = people(m["der"]), people(m["izq"])
check("mismo avance en los dos sentidos", m["xd"], m["xi"])
assert len(a) == 24, len(a)
check("espejado", sorted((248 - x, y, t, p | 0x40) for x, y, t, p in a), b)
seen = {m[f"d{i}"][0] for i in range(16)}
check("salen para los dos lados", seen, {0, 0x40})
