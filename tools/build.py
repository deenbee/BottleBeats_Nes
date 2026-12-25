"""Construye build/bottlebeats.nes.   Uso: python tools/build.py"""
import os
import re
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import asm6502
import mkchr
import mkrace
import songs

CPU = 1789773
FX = "-ASVRPDNC"
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def note_value(name, track):
    """Nombre -> valor de celda (2..61). El bajo empieza en C1, los pulsos en C2."""
    m = re.fullmatch(r"([A-G]#?)(\d)(\+?)", name)
    octave = int(m.group(2)) + (1 if m.group(3) else 0)      # 'G#0+' = una octava mas (fuera de rango)
    idx = NOTES.index(m.group(1)) + 12 * (octave - (1 if track == 0 else 2))
    assert 0 <= idx < 60, name
    return idx + 2


def cells(text, track):
    toks = text.split()
    assert len(toks) == 16, (len(toks), text)
    n, i, p = [0] * 16, [0] * 16, [0] * 16
    for s, t in enumerate(toks):
        if t == ".":
            continue
        if t == "=":
            n[s] = 1
            continue
        m = re.fullmatch(r"([A-G]#?\d\+?):(\d)(?:/(\w)(\w\w))?", t)
        assert m, t
        n[s] = note_value(m.group(1), track)
        i[s] = int(m.group(2)) | ((FX.index(m.group(3)) if m.group(3) else 0) << 4)
        p[s] = int(m.group(4), 16) if m.group(4) else 0
    return n + i + p


def pattern(d):
    hit, acc = [0] * 16, [0] * 16
    for b, lane in enumerate(songs.LANES):
        row = d.get(lane, "." * 16)
        assert len(row) == 16, row
        for s, c in enumerate(row):
            hit[s] |= (c in "xX") << b
            acc[s] |= (c == "X") << b
    out = hit + acc
    for t, k in enumerate(("BASS", "SYN1", "SYN2")):
        out += cells(d.get(k, ". " * 16), t)
    assert len(out) == 176
    return out


def song_bytes(s):
    pats = [pattern(p) for p in s["patterns"]]
    order = [o - 1 for o in s["order"]]
    assert max(order, default=0) < max(len(pats), 1)
    head = list(b"BBN1") + [s["bpm"], s["swing"], len(order), 0] + list(s["name"].encode().ljust(8)[:8])
    head += sum(s["inst"], []) + [16] * 32 + [0] * 16 + order + [0] * (128 - len(order))
    assert len(head) == 256
    return head + sum(pats, []), len(pats)


# ------------------------------------------------------------ samples DPCM
def dpcm(x):
    """Onda -1..1 a 1 bit delta (33144 Hz), con largo 16n+1 bytes."""
    x = np.concatenate([x, np.zeros(200)])                     # el recorte a 16n+1 cae en silencio
    n = (len(x) // 8 - 1) // 16 * 16 + 1
    level, bits = 64, []
    for v in x[:n * 8]:
        up = v * 60 + 64 > level
        if up and level <= 125:
            level += 2
        elif not up and level >= 2:
            level -= 2
        bits.append(up)
    assert level == 64, level                                  # si no, el nivel deriva en cada golpe
    return bytes(sum(bits[i + b] << b for b in range(8)) for i in range(0, len(bits), 8))


def samples():
    """Kick '909 Punch' y snare '909' con las formulas del Drum Synth de Bottle Beats mini."""
    fs = CPU / 54
    rng = np.random.default_rng(7)
    env = lambda t, d: np.exp(-t / d)
    t = np.arange(int(fs * 0.17)) / fs
    f = 50 + 250 * np.exp(-t / 0.022)
    kick = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / fs) * env(t, 0.10)) * np.clip((0.17 - t) / 0.03, 0, 1)
    t = np.arange(int(fs * 0.16)) / fs
    tone = np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 220 * 1.62 * t)
    noise = np.convolve(rng.standard_normal(len(t)), np.ones(3) / 3, "same")
    snare = np.tanh(0.8 * tone * env(t, 0.05) + 1.3 * noise * env(t, 0.055)) * np.clip((0.16 - t) / 0.03, 0, 1)
    return [dpcm(0.9 * kick), dpcm(0.85 * snare)]


# ------------------------------------------------------------ tablas
def byte_rows(data):
    data = [int(v) & 255 for v in data]
    return "".join("  .byte " + ",".join(map(str, data[i:i + 24])) + "\n" for i in range(0, len(data), 24))


NOISE = [  # (volumen, periodo | $80 = modo metalico) por cuadro
    [(11, 9), (6, 12), (3, 13)],                                                               # kick (click)
    [(15, 5), (12, 6), (10, 6), (8, 7), (7, 7), (5, 6), (4, 6), (3, 6), (2, 5), (1, 5)],       # snare
    [(9, 2), (5, 1), (2, 1)],                                                                  # hat cerrado
    [(10, 2), (9, 1), (8, 2), (7, 1), (7, 1), (6, 1), (5, 1), (5, 1), (4, 1), (3, 1), (3, 1), (2, 1), (1, 1)],
    [(12, 6), (3, 6), (12, 5), (3, 6), (13, 6), (10, 7), (7, 7), (5, 7), (4, 7), (2, 7), (1, 7)],   # clap
    [],
    [(9, 0x83), (6, 0x83), (4, 0x83), (2, 0x83)],                                              # perc
]
TRI = [  # Hz por cuadro
    [260, 170, 115, 85, 68, 58, 52, 48, 46],
    [260, 200, 170],
    [210, 180, 155, 138, 124, 112, 103, 95, 88, 82],
]


def gen(race):
    _, _, tables, words, const, small = race
    o = ["; generado por tools/build.py - no editar\n"]
    per = [min(2047, round(CPU / (16 * 440 * 2 ** ((36 + i - 69) / 12))) - 1) for i in range(76)]
    o += ["per_lo:\n", byte_rows(p & 255 for p in per), "per_hi:\n", byte_rows(p >> 8 for p in per)]
    pal = [min(2047, round(1662607 / (16 * 440 * 2 ** ((36 + i - 69) / 12))) - 1) for i in range(76)]
    o += ["pal_lo:\n", byte_rows(p & 255 for p in pal), "pal_hi:\n", byte_rows(p >> 8 for p in pal)]
    pat = [0x6200 + 176 * i for i in range(32)]
    o += ["pat_lo:\n", byte_rows(p & 255 for p in pat), "pat_hi:\n", byte_rows(p >> 8 for p in pat)]
    o += ["multab:\n", byte_rows(max(round(a * b / 15), 1 if a and b else 0) for a in range(16) for b in range(16))]
    o += ["vibtab:\n", byte_rows(round(np.sin(2 * np.pi * p / 16) * d) for d in range(16) for p in range(16))]
    sp = [round(256 * (0.45 + 0.125 * lv) * k) for k in (1, .75, .95, .9, .6, 1.7, 1.1) for lv in range(1, 11)]
    o += ["speed_lo:\n", byte_rows(v & 255 for v in sp), "speed_hi:\n", byte_rows(v >> 8 for v in sp)]
    for i, m in enumerate(NOISE):
        o += [f"nm{i}:\n", byte_rows(sum(([v, p] for v, p in m), []) + [255])]
    for i, m in enumerate(TRI):
        ps = [round(CPU / (32 * f)) - 1 for f in m]
        o += [f"tm{i}:\n", byte_rows(sum(([p & 255, p >> 8] for p in ps), []) + [0, 255])]
    for n, k in (("nmac", len(NOISE)), ("tmac", len(TRI))):
        for part, c in (("lo", "<"), ("hi", ">")):
            o.append(f"{n}_{part}: .byte " + ", ".join(f"{c}{n[0]}m{i}" for i in range(k)) + "\n")
    o += [f"{k} = {v}\n" for k, v in const.items()]
    for k, v in {**tables, **small}.items():
        o += [f"{k}:\n", byte_rows(v)]
    for k, v in words.items():
        o += [f"{k}_{part}: .byte " + ", ".join(f"{c}({e})" for e in v) + "\n" for part, c in (("lo", "<"), ("hi", ">"))]
    empty = dict(name="EMPTY", bpm=125, swing=0, inst=songs.TECHNO["inst"], patterns=[], order=[1])
    allsongs = [song_bytes(s) for s in songs.SONGS + [empty]]
    for part, c in (("lo", "<"), ("hi", ">")):
        o.append(f"demo_{part}: .byte " + ", ".join(f"{c}song{i}" for i in range(len(allsongs))) + "\n")
    o.append("demo_n: .byte " + ",".join(str(n) for _, n in allsongs) + "\n")
    o.append("t_demo:\n" + "".join(f'  .byte "{t}",0\n' for t in songs.TITLES))
    for i, (b, _) in enumerate(allsongs):
        o += [f"song{i}:\n", byte_rows(b)]
    # los samples DMC deben estar en $C000-$FFFF, alineados a 64
    o.append(".org $F800\n")
    smp = samples()
    for i, b in enumerate(smp):
        o += [f".align 64\ndmc{i}:\n", byte_rows(b)]
    o.append("dmc_addr: .byte " + ", ".join(f"(dmc{i}-$C000)/64" for i in range(len(smp))) + "\n")
    o.append("dmc_len: .byte " + ",".join(str((len(b) - 1) // 16) for b in smp) + "\n")
    return "".join(o)


def main():
    race = mkrace.build()
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    with open(os.path.join(ROOT, "build", "gen.asm"), "w", newline="\n") as f:
        text = gen(race)
        # firma de la version: cambia con cualquier cambio de codigo, datos o graficos
        src = sorted(x for x in os.listdir(os.path.join(ROOT, "src")) if x.endswith(".asm"))
        crc = zlib.crc32((text + "".join(open(os.path.join(ROOT, "src", x), encoding="utf-8").read() for x in src)).encode())
        crc = zlib.crc32(mkchr.build() + race[0] + race[1], crc)
        f.write(text + f"BUILD = {crc & 0xFFFF or 1}\n")
    a = asm6502.assemble(os.path.join(ROOT, "src", "main.asm"))
    head = b"NES\x1a" + bytes([2, 2, 0x13, 0, 1]) + bytes(7)      # mapper 1, bateria, 8 KB de RAM
    rom = head + bytes(a.out) + mkchr.build() + race[0] + race[1]
    path = os.path.join(ROOT, "build", "bottlebeats.nes")
    open(path, "wb").write(rom)
    with open(os.path.join(ROOT, "build", "symbols.txt"), "w") as f:
        for k, v in sorted(a.sym.items(), key=lambda x: x[1]):
            f.write(f"{v:04X} {k}\n")
    print(f"{path}: {len(rom)} bytes, {sum(a.used)} de 32768 bytes de PRG usados")
    print("fin de zeropage $%02X, bss $%04X" % (a.pc["zeropage"], a.pc["bss"]))


if __name__ == "__main__":
    main()
