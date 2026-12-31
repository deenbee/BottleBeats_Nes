"""Editor de bateria: controles, presets, samples, guardado, y que cada preset suene como dice tools/drums.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import drums
from nes import REGION, SYM, Nes, forget

D = SYM["s_drum"]


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def editor():
    """De SEQ a SYN; a la izquierda del instrumento 0 esta CLAV, y nueve mas alla SMPL y PERC."""
    forget("drums")
    n = Nes().press("S+R").wait(20).press("S+R").wait(20).press("S+R").wait(30).read("scr", "scr").read("fab", D, 128)
    n.press("L").wait(30).read("cur", "curx", 3).press("B+U").wait(30).read("clav", D + 120, 8)               # CLAVE -> KICK HARD
    n.press("D", "D", "B+L").wait(5).read("col", D + 120, 8).press("U", "U")
    n.press(*["L"] * 8).wait(30).press("B+U").wait(5).read("s0", D + 56, 8).press("D", *["B+U"] * 9).wait(5).press("D", "B+R", "B+R")
    n.press("D", "B+U").wait(5).read("s1", D + 56, 8)
    n.press("L", "U", "U", "U", *["B+D"] * 9).wait(20).read("perc", D + 48, 8).press("B+U").wait(20)
    n.press(*["R"] * 2).wait(30).press("R", "R").read("fin", D, 128).read("inst", "s_inst", 128).wait(10).run(save="drums")
    m = n.mem
    check("estamos en SYN", m["scr"][0], 2)
    check("de fabrica", m["fab"], bytes(drums.kit()))
    check("a la izquierda del 0", m["cur"][2], 31)
    check("preset nuevo", list(m["clav"]), drums.preset(16))
    check("color a mano", list(m["col"]), drums.preset(16)[:2] + [3] + drums.preset(16)[3:])
    check("SMPL no tiene preset", list(m["s0"]), drums.SMPL)
    check("samples elegidos, con tope", list(m["s1"]), [0, 7, 3] + drums.SMPL[3:])
    check("el preset baja hasta 0", list(m["perc"]), drums.preset(0))
    g = Nes().read("d", D, 128).run(save="drums")
    forget("drums")
    check("queda guardado", g.mem["d"], m["fin"])


def pages():
    """La salida del ruido y del triangle con cada preset, contra la tabla."""
    n = Nes(apu=True).wait(20)
    at = {}
    for k in range(32):
        n.poke(D + 48, drums.preset(k)).wait(2).poke("pv_req", [6])
        at[k] = n.t
        n.wait(66).read(f"e{k}", "n_on").read(f"f{k}", "t_on")
    n.run()
    by = {}
    for f, a, v in n.log:
        by.setdefault(f, {})[a] = v
    mul, rate = drums.pitch_mul(), drums.len_rate()

    def walk(shape, r):
        out, acc, pos = [], 0, 0
        while pos < len(shape):
            out.append(shape[pos])
            acc += r
            while acc >= 32 and pos < len(shape):
                acc, pos = acc - 32, pos + 1
        return out

    for k in range(32):
        _, nz, col, nl, vol, tr, pit, tl = drums.preset(k)
        want = [(max(1 if vol else 0, round(v * vol / 15)), max(0, min(15, (p & 15) + 8 - col)) | p & 128) for v, p in walk(drums.NOISE[nz], rate[nl])]
        fr = [by.get(f, {}) for f in range(at[k], at[k] + 66)]
        got = [(d[0x400C] & 15, d[0x400E]) for d in fr if 0x400E in d]
        assert len(got) == len(want) and all(abs(a[0] - b[0]) <= 1 and a[1] == b[1] for a, b in zip(got, want)), (k, got, want)
        want = [min(2047, (round(drums.CPU / 32 / f) - 1) * mul[pit] // 64) for f in walk(drums.TRI[tr], rate[tl])]
        lo = [d[0x400A] for d in fr if d.get(0x4008) == 255]
        assert lo == [p & 255 for p in want], (k, lo, want)
        assert not n.mem[f"e{k}"][0] and not n.mem[f"f{k}"][0], k
    print("ok los 32 presets suenan como la tabla")


def smp():
    """Cada sample, y la afinacion con sus topes."""
    n = Nes(apu=True).wait(20)
    at = []
    for s in range(len(drums.SAMPLES)):
        for p in (0, 8, 15):
            n.poke(D + 57, [0, s]).poke(D + 62, [p]).wait(2).poke("pv_req", [7])
            at.append((n.t, s, p))
            n.wait(25)
    n.read("a", "dmc_addr", 8).read("l", "dmc_len", 8).run()
    data = drums.samples()
    for t, s, p in at:
        g = {}
        for f, a, v in n.log:
            if t <= f < t + 20 and 0x4010 <= a <= 0x4013:
                g.setdefault(a, v)
        want = {0x4010: max(0, min(15, drums.RATE[s] + p - 8)), 0x4011: 64, 0x4012: n.mem["a"][s], 0x4013: (len(data[s]) - 1) // 16}
        assert g == want, (s, p, g, want)
    print("ok los samples y su afinacion")


part = sys.argv[1] if len(sys.argv) > 1 else ""
for f in (editor, pages, smp):
    if part in ("", f.__name__):
        f()
