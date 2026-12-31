"""Prueba tools/sav2demo.py de punta a punta: compone en la ROM, convierte el .sav o un estado, arma otra ROM y compara lo que suena."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]
import nes
import sav2demo
from nes import Nes, emulator, forget

# un estado de Mesen (.mss) unos cuadros antes de terminar: solo se puede crear mientras corre la CPU
nes.LUA += """
local made = false
emu.addMemoryCallback(function()
  if not made and n >= LAST - 4 then
    made = true
    print('MSS ' .. hex(emu.createSavestate()))
  end
end, emu.callbackType.exec, %(nmi)d, %(nmi)d)
"""
run0 = subprocess.run


def run(*a, **k):
    """Guarda en T/estado.mss el estado de la ultima corrida."""
    r = run0(*a, **k)
    for l in (r.stdout or "").splitlines():
        if l.startswith("MSS "):
            open(os.path.join(T, "estado.mss"), "wb").write(bytes.fromhex(l[4:]))
    return r


subprocess.run = run
T = tempfile.mkdtemp(prefix="bottlebeats_sav_")


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def tool(*a):
    r = subprocess.run([sys.executable, os.path.join(T, "tools", a[0]), *a[1:]], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def use(d):
    """Las proximas corridas usan la ROM de d/build."""
    nes.ROM = os.path.join(d, "build", "bottlebeats.nes")
    nes.SYM.clear()
    for l in open(os.path.join(d, "build", "symbols.txt")):
        v, k = l.split()
        nes.SYM[k] = int(v, 16)


def left(n, k):
    for _ in range(k):
        n.press("S+L").wait(20)
    return n


def play(n, save=None):
    """Toca la cancion desde el principio y devuelve los registros del sonido, sin la hora."""
    n.wait(30).poke("frame", [8])
    t = n.t
    n.press("T").wait(900).run(save=save)
    return [v[1:] for v in n.log if v[0] > t]


try:
    for d in ("src", "tools", "assets"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(T, d), ignore=shutil.ignore_patterns("__pycache__"))
    P = nes.SYM["s_pat"]
    # ACID con cambios: tempo, volumen, el instrumento F retocado y en uso, y un patron que no esta en SONG
    forget("compuesta")
    n = left(Nes(), 2).press("D", "D", "D", "D", "A", "A").wait(30)
    n.poke("s_bpm", [141]).poke("s_mix", [3]).poke(nes.SYM["s_inst"] + 15 * 8, [2, 5, 9, 12]).poke(P + 32, [20]).poke(P + 48, [15])
    n.poke("s_pat2", [255, 0, 16, 4, 64, 8, 16, 2, 1, 128, 16, 32, 0, 6, 16, 0] + [255, 0, 0, 4] + [0] * 12).poke("s_mix2", [5])
    n.poke("s_drum", [16, 2, 4, 4, 11, 1, 10, 6]).poke(nes.SYM["s_drum"] + 57, [2, 4])
    n.poke(P + 31 * 176, [1]).wait(10).run(save="compuesta")
    sav = os.path.join(emulator(), "Saves", "compuesta.sav")
    before = open(sav, "rb").read()
    head, pats, extra, notes = sav2demo.convert(before)
    state = open(os.path.join(T, "estado.mss"), "rb").read()
    check("el estado guardado da lo mismo que el .sav", (state[:3], sav2demo.convert(state) == (head, pats, extra, notes)), (b"MSS", True))
    check("avisa lo que cambia", [s.split(":")[0].split(" pasa")[0] for s in notes], ["quedan afuera los patrones que no estan en SONG", "el instrumento F"])
    check("segunda pagina de bateria", (head[7], len(extra), extra[0], list(extra[-136:-128])), (3, len(pats) * 32 + 136, 255, [5] + [0] * 7))
    check("sonidos de bateria", (list(extra[-128:-120]), list(extra[-71:-69])), ([16, 2, 4, 4, 11, 1, 10, 6], [2, 4]))
    check("tempo y volumen", (head[4], head[0x70]), (141, 3))
    r, o = tool("sav2demo.py", sav, "mi", "tema")
    check("agrega la demo", (r, os.listdir(os.path.join(T, "demos"))), (0, ["01_mi_tema.json"]))
    check("rechaza titulos largos", tool("sav2demo.py", sav, "UN TITULO DEMASIADO LARGO")[0], 1)
    bad = os.path.join(T, "malo.sav")
    open(bad, "wb").write(bytes(8192))
    check("rechaza un .sav sin cancion", tool("sav2demo.py", bad, "X")[0], 1)
    r, o = tool("build.py")
    assert r == 0, o
    # la original, desde su .sav, y la demo cargada en la ROM nueva: mismos registros
    a = play(left(Nes(apu=True), 3), save="compuesta")
    use(T)
    m = left(Nes(apu=True), 2).press("R", "R", "D").read("fila", "cury", 5).press("A", "A").wait(30).read("bpm", "s_bpm")
    b = play(left(m, 1))
    check("la demo nueva carga", (m.mem["fila"][4], m.mem["bpm"][0]), (17, 141))
    q = min(len(a), len(b)) - 40
    assert q > 200, (len(a), len(b))
    check(f"suena igual ({q} registros)", a[:q] == b[:q], True)

    # muchas demos: varias paginas, y la ultima carga; y si no entran, avisa
    for i in range(2, 6):
        shutil.copy(os.path.join(T, "demos", "01_mi_tema.json"), os.path.join(T, "demos", f"{i:02d}_copia.json"))
    r, o = tool("build.py")
    assert r == 0, o
    use(T)
    n = left(Nes(), 2).press("U", "U", "A", "A").wait(30).read("c", "cury", 5).read("bpm", "s_bpm").read("pat", P, 176).run()
    check("la ultima demo carga", (n.mem["c"][4], n.mem["bpm"][0], n.mem["pat"]), (21, 141, pats[0]))
    for i in range(6, 31):
        shutil.copy(os.path.join(T, "demos", "01_mi_tema.json"), os.path.join(T, "demos", f"{i:02d}_copia.json"))
    r, o = tool("build.py")
    check("avisa si no entran", (r != 0, "no entran mas demos" in o), (True, True))
finally:
    forget("compuesta")
    shutil.rmtree(T, ignore_errors=True)
