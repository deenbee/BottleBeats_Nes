"""Prueba los controles: editar, acento, mute, copiar/pegar, patron, instrumentos, cancion y guardado."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import songs
from nes import SYM, Nes, forget

P = SYM["s_pat"]


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


# cancion vacia y edicion en SEQ
n = Nes()
n.press("S+L").wait(20).press("S+L").wait(20).press("U", "A", "A").wait(20).press("S+R").wait(20).press("S+R").wait(20)
n.read("vacio", P, 176).read("scr", "scr").read("oamhdr", "s_bpm")
n.press("A", "R", "R", "A", "B+U").read("d1", P, 32)               # kick en 1 y 3, acento en 3
n.press("A").read("d2", P, 32)                                      # quitar 3 borra su acento
n.press("U", "A", "B+U", "B+R").read("syn2", P + 128, 48)          # SYN2 paso 3: C-4 -> C#4 -> C#5
n.press("S+A").read("mute", "mute_m").press("S+A").read("mute2", "mute_m")
n.press("S+B", "S+U").wait(20).read("pat", "cur_pat").press("S+T").read("pegado", P + 176, 176).read("orig", P, 176)
n.press("S+D").wait(20).press("S+D").wait(20).read("patw", "cur_pat").run()
m = n.mem
check("cancion vacia", (sum(m["vacio"]), m["scr"][0], m["oamhdr"][0]), (0, 0, 125))
check("pasos y acento", [i for i, v in enumerate(m["d1"]) if v], [0, 2, 18])
check("quitar paso", [i for i, v in enumerate(m["d2"]) if v], [0])
check("nota en SYN2", (m["syn2"][2], m["syn2"][18]), (26 + 1 + 12, 2))
check("mute", (m["mute"][0], m["mute2"][0]), (4, 0))
check("copiar y pegar", (m["pat"][0], m["pegado"]), (1, m["orig"]))
check("patrones dan la vuelta", m["patw"][0], 31)

# tracker, instrumentos, cancion
n = Nes()
n.press("S+L").wait(20).press("S+L").wait(20).press("U", "A", "A").wait(20).press("S+R").wait(20).press("S+R").wait(20).press("S+R").wait(20)
n.press("A").read("n1", P + 32, 48).press("R", "B+U", "B+U").press("R", "B+U").press("R", "B+U", "B+U", "B+U")
n.press("R", "B+U", "B+D", "B+D").read("n2", P + 32, 48)
n.press("L", "L", "L", "L", "A").read("n3", P + 32, 1).press("A").read("n4", P + 32, 1)
n.press("S+R").wait(20).press("S+R").wait(20).press("B+D").read("i0", "s_inst", 1).press("D", "B+U").read("i1", "s_inst", 2)
n.press("A").wait(4).read("vol", "v_vol", 3).wait(60).read("vol2", "v_vol", 3)
n.press("S+R").wait(20).press("S+R").wait(20).press("S+R").wait(20).press("B+U", "B+R").read("bpm", "s_bpm").press("D", "B+D").read("sw", "s_swing")
n.press("B+U").read("sw1", "s_swing").press("D", "D", "B+L").read("st", "s_plen", 2)
n.press("D", "B+U", "R", "R", "B+R", "A").read("ord", "s_order", 4).read("len", "s_len").run()
m = n.mem
check("nota en tracker", m["n1"][0], 14)
check("instrumento, efecto y parametro", (m["n2"][16], m["n2"][32]), (0x12, 0x3F))
check("OFF y vacio", (m["n3"][0], m["n4"][0]), (1, 0))
check("instrumento", (m["i0"][0], m["i1"][1]), (0, 10))
check("escuchar instrumento", (m["vol"][1] > 0, m["vol2"][1]), (True, 0))
check("BPM", m["bpm"][0], 134)
check("swing con limite en 0", (m["sw"][0], m["sw1"][0]), (0, 1))
check("pasos por patron", tuple(m["st"]), (8, 16))
check("orden y largo", (list(m["ord"]), m["len"][0]), ([1, 0, 8, 0], 3))

# polirritmia: con 8 pasos el patron da la vuelta; tambien cambio de patron en vivo y parada en silencio
n = Nes()
n.press("S+L").wait(20).press("S+L").wait(20).press("S+L").wait(20).press("D", "D", "D", "B+L").wait(5).press("S+R").wait(20).press("S+R").wait(10).press("S+R").wait(20)
n.press("T")
for k in range(60):
    n.wait(3).read(f"s{k}", "vis_step")
n.press("S+U").read("sig", "cur_pat").read("aun", "vis_pat").wait(70).read("ya", "vis_pat")
n.press("T").wait(12).read("vol", "v_vol", 3).read("noise", "n_on").read("play", "play").run()
m = n.mem
check("patron de 8 pasos", {m[f"s{k}"][0] for k in range(60)}, set(range(8)))
check("patron encolado", (m["sig"][0], m["ya"][0]), (1, 1))
check("silencio al parar", (sum(m["vol"]), m["noise"][0], m["play"][0]), (0, 0, 0))

# guardado: editar, apagar y volver a encender
forget("guardado")
Nes().press("D", "R", "A").wait(10).run(save="guardado")
n = Nes().read("paso", P, 16).read("name", "s_name", 8).run(save="guardado")
forget("guardado")
check("guardado con bateria", (n.mem["paso"][1] & 2, n.mem["name"]), (2, b"TECHNO  "))

# un estado guardado con otra version del ROM (otra firma) reinicia limpio y conserva la cancion
n = Nes().press("D", "R", "A").press("S+L").wait(25).read("antes", "scr").poke("cury", [0, 0, 0, 0, 0, 3]).poke("SIG", [1, 2])
n.wait(60).read("scr", "scr").read("cur", "cury", 8).read("paso", P, 16).read("sig", "SIG", 2).run()
m = n.mem
check("estado de otra version: reinicia", (m["antes"][0], m["scr"][0], sum(m["cur"]), m["paso"][1] & 2), (5, 0, 0, 2))
check("firma repuesta", m["sig"][0] | m["sig"][1] << 8, SYM["BUILD"])

# 16 instrumentos en dos paginas, demos en dos paginas y ABOUT
F = [v for i in songs.INST2 for v in i]
n = Nes().read("fab", SYM["s_inst"] + 64, 64).press("S+R").wait(20).press("S+R").wait(20).press("S+R").wait(20)
n.press(*["L"] * 17, "D", "B+U").read("if", SYM["s_inst"] + 121).read("cx", "curx", 8)
n.press("S+L", "S+L").wait(20).press("R", "R", "B+D").read("inst", P + 80 + 16, 1)          # instrumento de la primera nota de SYN1: 1 -> 0 -> F
n = n.press("R", "L", "B+D").read("inst2", P + 80 + 16, 1)
n.press("S+L").wait(20).press("S+L").wait(20).press("S+L").wait(20).read("scr", "scr").press("R").read("c1", "cury", 8).press("D", "D", "A", "A").wait(30).read("name", "s_name", 8)
n.read("nuevos", SYM["s_inst"], 128).press("L").read("c2", "cury", 8).press("S+R").wait(20).press("U", "A").wait(10).read("about", "g_mode").press("B").wait(5).read("menu", "g_mode").run()
m = n.mem
check("instrumentos de fabrica", list(m["fab"]), F)
check("editar el F", (m["if"][0], m["cx"][2]), (F[57] + 1, 15))
check("pagina 2 de DEMO", (m["scr"][0], m["c1"][4], m["name"], m["c2"][4]), (4, 8, b"FUNKBOTL", 2))
check("cargar repone 8-F", list(m["nuevos"]), [v for i in songs.FUNK["inst"] for v in i] + F)
check("ABOUT y volver", (m["about"][0], m["menu"][0]), (4, 0))
