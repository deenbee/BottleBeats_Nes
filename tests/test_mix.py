"""Prueba la pestana MIX: volumen, mute, solo, vumetros y tiempos."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import Nes


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def mix(**k):
    return Nes(**k).press("S+R").wait(10).press("S+R").wait(10).press("S+R").wait(10).press("S+R").wait(30)


# controles
n = mix().read("scr", "scr").press("L").read("kick", "s_mix")
n.press("D", "L", "L", "L", "R").read("snar", "s_mix", 11).key("L").wait(120).key("").wait(3).read("min", "s_mix", 11)
n.press("A").read("mute", "mute_d").press("A").read("mute0", "mute_d")
n.press("B+A").read("solo", "mute_d").read("solom", "mute_m").press("B+A").read("solo0", "mute_d").read("solom0", "mute_m")
n.press("U", "U").read("cy", "cury", 7).press("B+A").read("s2", "mute_d").read("s2m", "mute_m").run()
m = n.mem
check("pestana MIX", m["scr"][0], 6)
check("kick sin control de volumen", m["kick"][0], 0)
check("volumen", list(m["snar"]), [0, 2] + [0] * 9)
check("volumen minimo", m["min"][1], 15)
check("mute", (m["mute"][0], m["mute0"][0]), (2, 0))
check("solo en bateria", (m["solo"][0], m["solom"][0], m["solo0"][0], m["solom0"][0]), (0xFD, 7, 0, 0))
check("solo en SYN2", (m["cy"][6], m["s2"][0], m["s2m"][0]), (10, 0xFF, 3))


# el volumen llega al chip: demo Techno en bucle, comparando los registros
def peaks(att):
    n = mix(apu=True).poke("s_mix", att).poke("mute_d", [1]).press("T")     # sin el click del kick
    t = n.t
    n.wait(420).run()
    vol = lambda a: max((v & 15 for f, r, v in n.log if r == a and f > t), default=0)
    return vol(0x4000), vol(0x400C)


with ThreadPoolExecutor(3) as ex:
    full, half, zero = ex.map(peaks, ([0, a, a, a, a, 0, a, 0, 0, a, a] for a in (0, 8, 15)))
print("   volumen maximo pulse 1 / noise:", full, half, zero)
assert full[0] > half[0] > 0 and full[1] > half[1] > 0
check("volumen 0 calla", zero, (0, 0))

# vumetros con la demo mas cargada: suben, bajan a cero al parar, sin perder cuadros ni salir del vblank
n = Nes().press("S+L").wait(20).press("S+L").wait(20).press(*["D"] * 7, "A", "A").wait(20).press("S+L").wait(20).press("S+L").wait(20).press("S+L").wait(40)
n.read("scr", "scr").press("T").poke("a_pos", [4]).wait(5).miss(True)
for i in range(60):
    n.wait(6).read(f"v{i}", "vu", 11).read(f"p{i}", "vpk", 11)
    if i == 40 and len(sys.argv) > 1:
        n.shot(sys.argv[1])
n.miss(False).press("T").wait(160).read("vf", "vu", 11).read("pf", "vpk", 11).run()
m = n.mem
top = [max(m[f"v{i}"][k] for i in range(60)) for k in range(11)]
print("   maximos", top, "cuadros perdidos", n.missed, "vblank", n.late)
assert m["scr"][0] == 6 and all(top[k] for k in (0, 1, 2, 8, 9, 10)) and max(top) <= 16
assert all(m[f"p{i}"][k] >= m[f"v{i}"][k] for i in range(60) for k in range(11))
check("vumetros a cero al parar", sum(m["vf"]) + sum(m["pf"]), 0)
check("vblank", n.late[0], 0)
assert n.missed <= 4, n.missed
print("ok sin perder cuadros")


def palette():
    """Una paleta ajena (estado guardado de una version anterior) se corrige sola en menos de un segundo."""
    n = Nes().press("S+R", "S+R", "S+R", "S+R").wait(30).read_palette("bien").palette([0x0F, 0x00, 0x16, 0x30] * 4)
    n.read_palette("mal").wait(45).read_palette("luego").run()
    assert n.mem["mal"] != n.mem["bien"] == n.mem["luego"], n.mem
    print("ok la paleta se recupera")


palette()
