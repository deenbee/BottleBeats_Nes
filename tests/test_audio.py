"""Reproduce una demo entera en modo cancion y mide tempo, afinacion, balance y registros.
Uso: python tests/test_audio.py 0..16 [salida.wav]    (variable REGION: Ntsc, Pal o Dendy)"""
import os
import sys
import wave

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import drums
import songs
from nes import REGION, ROM, SYM, Nes

FPS, CPU = dict(Ntsc=(60.0988, 1789773), Pal=(50.007, 1662607), Dendy=(50.007, 1773448))[REGION]
FS = 48000
i = int(sys.argv[1])
song = songs.SONGS[i]
bars = len(song["order"])
frames = int(bars * 16 * FPS * 15 / song["bpm"])

n = Nes(apu=True)
n.press("S+L").wait(25).press("S+L").wait(25)             # pestana DEMO
n.press(*["D"] * i, "A", "A").wait(25)
n.press("S+L").wait(25)                                   # pestana SONG
t0 = n.t
n.press("T")
for f in range(0, frames + 60, 30):
    n.wait(29).read(f"p{n.t}", "vis_step", 3)
n.read("reg", "region").read("lo", SYM["PER_LO"], 76).read("hi", SYM["PER_HI"], 76)
n.read("play", "play").read("bpm", "s_bpm").read("name", "s_name", 8)
n.run()
assert n.mem["play"] == b"\x02" and n.mem["bpm"][0] == song["bpm"]
assert n.mem["name"].decode().strip() == song["name"], n.mem["name"]

assert n.mem["reg"][0] == ["Ntsc", "Pal", "Dendy"].index(REGION), n.mem["reg"]
a4 = n.mem["lo"][33] | n.mem["hi"][33] << 8                # La 4 = 440 Hz
cents = 1200 * np.log2(CPU / (16 * (a4 + 1)) / 440)
assert abs(cents) < 20, cents
# --- tempo y orden: posicion total segun el ROM contra la teorica
pts = [(int(k[1:]), v) for k, v in n.mem.items() if k[0] == "p" and k[1:].isdigit()]
xs, ys, wraps, prev = [], [], 0, -1
for t, (step, pat, pos) in pts:
    if pos * 16 + step < prev:
        wraps += 1
    prev = pos * 16 + step
    assert pat == song["order"][pos] - 1, (pos, pat)
    xs.append(t)
    ys.append(prev + wraps * bars * 16)
bpm = np.polyfit(xs, ys, 1)[0] * FPS * 60 / 4
assert wraps == 1, "la cancion no volvio al inicio"
assert abs(bpm - song["bpm"]) < 0.25, bpm

# --- sintesis simple a partir de los registros
prg = open(ROM, "rb").read()[16 + 0x18000:16 + 0x20000]
by = {}
for f, a, v in n.log:
    by.setdefault(f, []).append((a, v))
reg, start = {a: 0 for a in range(0x4000, 0x4018)}, t0
spf = FS / FPS
out = {k: [] for k in ("pul1", "pul2", "tri", "noi", "dmc")}
ph, dmc, periods = dict.fromkeys(out, 0.0), None, {"pul1": set(), "pul2": set(), "tri": set()}
DUTY = np.array([[0, 1, 0, 0, 0, 0, 0, 0], [0, 1, 1, 0, 0, 0, 0, 0], [0, 1, 1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 1, 1, 1, 1]])
TRI = np.array(list(range(15, -1, -1)) + list(range(16)))
NP = [4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068]
rng = np.random.default_rng(1)
lf = [1]
for _ in range(32766):
    lf.append(lf[-1] >> 1 | ((lf[-1] ^ lf[-1] >> 1) & 1) << 14)
lf = 1 - (np.array(lf) & 1)
lm = [1]
for _ in range(92):
    lm.append(lm[-1] >> 1 | ((lm[-1] ^ lm[-1] >> 6) & 1) << 14)
lm = 1 - (np.array(lm) & 1)
lev = 64
for f in range(start, n.t):
    for a, v in by.get(f, []):
        reg[a] = v
        if a == 0x4011:
            lev, dmc = v, None
        if a == 0x4015 and v & 16:
            rate = drums.DMC_CLK[reg[0x4010] & 15]
            p, ln = reg[0x4012] * 64 + 0x4000, reg[0x4013] * 16 + 1
            b = np.unpackbits(np.frombuffer(prg[p:p + ln], np.uint8), bitorder="little")
            l = lev + np.cumsum(b.astype(int) * 4 - 2)
            assert l.min() >= -8 and l.max() <= 135, (l.min(), l.max())      # deriva si se corta a la mitad
            dmc, dpos = np.clip(l, 0, 127), 0.0
    m = int((f - start + 1) * spf) - int((f - start) * spf)
    k = np.arange(m)
    for c, b in (("pul1", 0x4000), ("pul2", 0x4004)):
        per = reg[b + 2] | (reg[b + 3] & 7) << 8
        vol = reg[b] & 15
        if vol:
            assert per >= 8, (c, per)
            periods[c].add(per)
        inc = CPU / (16 * (per + 1)) / FS * 8
        out[c].append(DUTY[reg[b] >> 6][((ph[c] + k * inc) % 8).astype(int)] * vol)
        ph[c] = (ph[c] + m * inc) % 8
    per = reg[0x400A] | (reg[0x400B] & 7) << 8
    on = reg[0x4008] & 127
    inc = CPU / (per + 1) / FS if on else 0
    out["tri"].append(TRI[((ph["tri"] + k * inc) % 32).astype(int)])
    ph["tri"] = (ph["tri"] + m * inc) % 32
    inc = CPU / NP[reg[0x400E] & 15] / FS
    s = lm if reg[0x400E] & 128 else lf
    out["noi"].append(s[((ph["noi"] + k * inc) % len(s)).astype(int)] * (reg[0x400C] & 15))
    ph["noi"] = (ph["noi"] + m * inc) % len(s)
    if dmc is not None:
        q = np.minimum(dpos + k * CPU / rate / FS, len(dmc) - 1).astype(int)
        out["dmc"].append(dmc[q])
        dpos += m * CPU / rate / FS
        lev = int(dmc[-1]) if dpos >= len(dmc) else int(dmc[q[-1]])
    else:
        out["dmc"].append(np.full(m, lev))
o = {k: np.concatenate(v).astype(float) for k, v in out.items()}
w = dict(pul1=0.00752, pul2=0.00752, tri=0.00851, noi=0.00494, dmc=0.00335)
rms = {k: float(np.std(o[k]) * w[k]) for k in w}
db = {k: round(20 * np.log10(max(v, 1e-6)), 1) for k, v in rms.items()}
mix = sum(o[k] * w[k] for k in w)
mix -= np.convolve(mix, np.ones(1200) / 1200, "same")
if len(sys.argv) > 2:
    with wave.open(sys.argv[2], "wb") as h:
        h.setnchannels(1), h.setsampwidth(2), h.setframerate(FS)
        h.writeframes((np.clip(mix / np.abs(mix).max() * 0.9, -1, 1) * 32767).astype("<i2").tobytes())
assert n.late[0] == 0, f"escrituras de video fuera de vblank: {n.late}"
print(f"OK {REGION} A4 {cents:+.0f} cents {song['name']:10} {bpm:.2f} BPM (pedido {song['bpm']}), {bars} compases + bucle, dB {db}, "
      f"pico {np.abs(mix).max():.2f}, vblank hasta linea {n.late[1]}")
