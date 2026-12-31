"""Segunda pagina de bateria: edicion, silencio, mixer, copiar y pegar, guardado, y que canal toma cada golpe."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import drums
from nes import SYM, Nes, forget

P2 = SYM["s_pat2"]
CRASH = 16


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def edit():
    forget("perc")
    n = Nes().press("U").wait(15).read("sin", "drpg").press("D").wait(15).read("con", "drpg").press(*["U"] * 11)    # arriba desde KICK: SYN2, pagina 2; y hasta RIM
    n.wait(5).press("A", "R", "A", "B+U").read("a", P2, 32).read("led", "led", 19)                       # RIM en 1 y 2, acento en 2
    n.press("A").read("b", P2, 32).press("S+A").read("mx", "mute_x").read("md", "mute_d").press("S+A")
    n.press("S+B", "S+U").wait(20).press("S+T").wait(20).read("peg", P2 + 32, 32)
    n.press("S+R").wait(15).press("S+R").wait(15).press("S+R").wait(15).press("S+R").wait(25)
    n.press("L", "L").read("mix", "s_mix2", 8).read("mix1", "s_mix", 11).press("D", "L").wait(3).read("fijo", "s_mix2", 8)
    n.press("B+A").read("solo", "mute_x").read("solod", "mute_d").read("solom", "mute_m").press("B+A").read("solo0", "mute_x")
    n.wait(10).run(save="perc")
    m = n.mem
    check("cambia de pagina en los bordes", (m["sin"][0], m["con"][0]), (0x80, 0))
    n2 = Nes().read("g", P2, 64).read("m", "s_mix2", 8).run(save="perc")
    forget("perc")
    return m, n2.mem


def sound():
    """Un golpe por vez, y combinaciones: fila que queda en el ruido y en el triangle."""
    alone = {11: (11, 11), 12: (None, 12), 13: (None, 13), 14: (None, 14), 15: (15, None), 16: (16, None), 17: (17, None), 18: (None, 18)}
    n = Nes().wait(10)
    for k in alone:
        n.poke("n_on", [0]).poke("t_on", [0]).poke("n_lane", [99]).poke("t_lane", [99]).poke("pv_req", [k]).wait(2)
        n.read(f"n{k}", "n_lane").read(f"t{k}", "t_lane").wait(60).read(f"e{k}", "n_on").read(f"f{k}", "t_on")
    # hat cerrado durante un crash: no lo corta; un snare si
    n.poke("pv_req", [CRASH]).wait(4).poke("pv_req", [2]).wait(2).read("hat", "n_lane").poke("pv_req", [1]).wait(2).read("snare", "n_lane")
    n.run()
    for k, w in alone.items():
        got = tuple(None if n.mem[c + str(k)][0] == 99 else n.mem[c + str(k)][0] for c in "nt")
        check(f"golpe {k}", got, w)
        check(f"golpe {k} termina", (n.mem[f"e{k}"][0], n.mem[f"f{k}"][0]), (0, 0))
    check("un hat no corta el crash y el snare si", (n.mem["hat"][0], n.mem["snare"][0]), (CRASH, 1))


def together():
    """En el secuenciador: kick + crash suenan los dos; snare + shaker, gana el snare."""
    s = SYM["s_pat"]
    n = Nes().press("S+L").wait(20).press("S+L").wait(20).press("U", "A", "A").wait(30).press("S+R").wait(20).press("S+R").wait(20)
    n.poke("s_pat", [1, 0, 0, 0, 2, 0, 0, 0, 4]).poke("s_pat2", [32, 0, 0, 0, 16, 0, 0, 0, 32]).press("T")
    for i in range(70):
        n.wait(1).read(f"s{i}", "vis_step").read(f"n{i}", "n_lane").read(f"t{i}", "t_lane")
    n.run()
    at = lambda k, v: {n.mem[f"{v}{i}"][0] for i in range(1, 70) if n.mem[f"s{i}"][0] == n.mem[f"s{i - 1}"][0] == k}
    check("kick con crash", (at(0, "n"), at(0, "t")), ({CRASH}, {0}))
    check("snare con shaker", at(4, "n"), {1})
    check("hat con crash", at(8, "n"), {CRASH})


def old():
    """Una cancion guardada con la 1.0: conserva todo, recibe los instrumentos 8-F y la segunda pagina vacia."""
    forget("vieja")
    n = Nes().press("D", "R", "A").wait(5).poke("s_pat2", [255] * 40).poke("s_mix2", [15] * 8).poke("s_inst", [9] * 128).poke("s_drum", [3] * 128)
    n.poke("i_mag", [0, 0]).poke("x_mag", [0, 0]).poke("d_mag", [0, 0]).wait(3).run(save="vieja")
    n = Nes().read("p", "s_pat", 16).read("i", "s_inst", 128).read("i0", "s_inst0", 64).read("x", P2, 1024).read("m", "s_mix2", 8).read("d", "s_drum", 128).run(save="vieja")
    forget("vieja")
    m = n.mem
    check("cancion vieja", (m["p"][1] & 2, m["i"][:64] == m["i0"], m["i"][64:72], sum(m["x"]) + sum(m["m"])),
          (2, True, bytes([0, 13, 12, 15, 2, 0, 0, 0]), 0))
    check("cancion vieja: bateria de fabrica", m["d"], bytes(drums.kit()))


m, g = edit()
check("pasos y acento", {i: v for i, v in enumerate(m["a"]) if v}, {0: 1, 1: 1, 17: 1})
check("quitar borra el acento", {i: v for i, v in enumerate(m["b"]) if v}, {0: 1})
check("mute de la segunda pagina", (m["mx"][0], m["md"][0]), (1, 0))
check("copiar y pegar", m["peg"], m["b"])
check("volumen de RIM, y KICK intacto", (m["mix"][0], sum(m["mix1"])), (2, 0))
check("COWB no tiene volumen", list(m["fijo"]), [2] + [0] * 7)
check("solo", (m["solo"][0], m["solod"][0], m["solom"][0], m["solo0"][0]), (0xFD, 0xFF, 7, 0))
check("guardado con bateria", (g["g"], list(g["m"])), (m["b"] + m["peg"], list(m["fijo"])))
sound()
together()
old()
