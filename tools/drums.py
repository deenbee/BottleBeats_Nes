"""Sonidos de bateria: formas de ruido y de tono, presets, y samples DPCM.

Cada golpe son 8 numeros de 0 a 15 (el preset, de 0 a 31), editables en la pestana SYN:
    preset, forma de ruido (0 = nada), color, largo, volumen, forma de tono (0 = nada), afinacion, largo
En color, largos y afinacion el 8 deja la forma como esta escrita aca. Los presets 0 a 15 son los de fabrica de cada fila.
"""
import numpy as np

CPU = 1789773

NOISE = [  # (volumen, periodo | $80 = modo metalico) por cuadro
    [],
    [(11, 9), (6, 12), (3, 13)],                                                               # 1 click del kick
    [(15, 5), (12, 6), (10, 6), (8, 7), (7, 7), (5, 6), (4, 6), (3, 6), (2, 5), (1, 5)],       # 2 snare
    [(9, 2), (5, 1), (2, 1)],                                                                  # 3 hat cerrado
    [(10, 2), (9, 1), (8, 2), (7, 1), (7, 1), (6, 1), (5, 1), (5, 1), (4, 1), (3, 1), (3, 1), (2, 1), (1, 1)],   # 4 hat abierto
    [(12, 6), (3, 6), (12, 5), (3, 6), (13, 6), (10, 7), (7, 7), (5, 7), (4, 7), (2, 7), (1, 7)],   # 5 clap
    [(9, 0x83), (6, 0x83), (4, 0x83), (2, 0x83)],                                              # 6 perc metalica
    [(11, 4), (5, 3)],                                                                         # 7 rim
    [(4, 1), (7, 0), (9, 1), (6, 0), (3, 0), (1, 0)],                                          # 8 shaker
    [(8, 0x81), (6, 0x80), (5, 0x81), (5, 0x80), (4, 0x81), (4, 0x80), (3, 0x81), (3, 0x80), (3, 0x81), (2, 0x80), (2, 0x81), (2, 0x80), (1, 0x81), (1, 0x80)],   # 9 ride
    [(15, 5), (14, 3)] + [(max(1, round(13 * .925 ** i)), 2 + (i % 3 == 1)) for i in range(34)],   # A crash
    [(14, 5)] + [(12, 5 + i % 2) for i in range(8)] + [(3, 6), (1, 6)],                        # B gate: parejo y se corta
    [(13, 6), (6, 6), (2, 6), (0, 6), (14, 5), (10, 6), (7, 6), (5, 6), (3, 6), (1, 6)],       # C flam: dos golpes
    [(max(1, 13 - i), 2 + i) for i in range(13)],                                              # D barrido hacia el grave
    [(12, 0x84), (11, 0x86), (10, 0x84), (9, 0x86), (7, 0x84), (6, 0x86), (4, 0x84), (3, 0x86), (2, 0x84), (1, 0x86)],   # E robot
    [(3 + i, 12 - i) for i in range(11)] + [(6, 2), (2, 2)],                                   # F al reves: crece
]
TRI = [  # Hz por cuadro
    [],
    [260, 170, 115, 85, 68, 58, 52, 48, 46],                                                   # 1 kick
    [260, 200, 170],                                                                           # 2 cuerpo del snare
    [210, 180, 155, 138, 124, 112, 103, 95, 88, 82],                                           # 3 tom
    [420, 345, 326, 318, 314, 312, 310, 310],                                                  # 4 conga aguda
    [290, 226, 210, 203, 200, 198, 196, 196, 196],                                             # 5 conga grave
    [540, 800, 540, 800, 540, 800, 540],                                                       # 6 cencerro
    [2500, 2500],                                                                              # 7 clave
    [1700],                                                                                    # 8 rim
    [180, 110, 80, 66, 60, 57, 55] + [54 - i * .7 for i in range(15)],                         # 9 kick 808
    [1900 * .72 ** i for i in range(11)],                                                      # A zap
    [160 * 1.13 ** i for i in range(10)],                                                      # B sube
    [660, 880, 660, 880, 660, 880, 660, 880, 660],                                             # C agogo
    [330, 262, 247, 240, 238, 330, 262, 247, 240, 238],                                          # D doble golpe
    [900, 760, 720],                                                                           # E madera
    [110] * 12,                                                                                # F nota pareja
]

# (nombre, ruido, color, largo, volumen, tono, afinacion, largo)
PRESETS = [
    ("KICK PUNCH", 1, 8, 8, 15, 1, 8, 8), ("SNARE TIGHT", 2, 8, 8, 15, 2, 8, 8), ("HAT CLOSED", 3, 8, 8, 15, 0, 8, 8), ("HAT OPEN", 4, 8, 8, 15, 0, 8, 8),
    ("CLAP", 5, 8, 8, 15, 0, 8, 8), ("TOM", 0, 8, 8, 15, 3, 8, 8), ("METAL TICK", 6, 8, 8, 15, 0, 8, 8), ("KICK DEEP", 1, 5, 8, 9, 9, 8, 8),
    ("RIMSHOT", 7, 8, 8, 15, 8, 8, 8), ("COWBELL", 0, 8, 8, 15, 6, 8, 8), ("CONGA HIGH", 0, 8, 8, 15, 4, 8, 8), ("CONGA LOW", 0, 8, 8, 15, 5, 8, 8),
    ("SHAKER", 8, 8, 8, 15, 0, 8, 8), ("CRASH", 10, 8, 8, 15, 0, 8, 8), ("RIDE", 9, 8, 8, 15, 0, 8, 8), ("CLAVE", 0, 8, 8, 15, 7, 8, 8),
    ("KICK HARD", 2, 4, 4, 11, 1, 10, 6), ("KICK SOFT", 0, 8, 8, 15, 1, 6, 7), ("SNARE GATED", 11, 8, 8, 14, 2, 7, 9), ("SNARE LO-FI", 2, 5, 10, 12, 2, 6, 10),
    ("SNARE FLAM", 12, 9, 8, 15, 2, 9, 8), ("BRUSH", 8, 6, 11, 11, 0, 8, 8), ("TOM HIGH", 1, 10, 6, 7, 3, 12, 7), ("TOM FLOOR", 1, 6, 9, 8, 3, 6, 11),
    ("TIMBALE", 7, 10, 9, 12, 4, 12, 8), ("AGOGO", 0, 8, 8, 15, 12, 9, 7), ("WOODBLOCK", 7, 9, 5, 7, 14, 8, 8), ("CONGA SLAP", 7, 7, 8, 13, 4, 9, 5),
    ("LASER", 0, 8, 8, 15, 10, 9, 9), ("ROBOT", 14, 8, 8, 14, 11, 9, 6), ("SWEEP DOWN", 13, 8, 9, 15, 10, 6, 8), ("REVERSE", 15, 9, 9, 14, 0, 8, 8),
]
assert len(NOISE) == len(TRI) == 16 and len(PRESETS) == 32
assert all(len(n) <= 12 and all(0 <= v < 16 for v in p) for n, *p in PRESETS)
ROWS = ["KICK", "SNAR", "HATC", "HATO", "CLAP", "TOM", "PERC", "SMPL", "RIM", "COWB", "CONH", "CONL", "SHAK", "CRSH", "RIDE", "CLAV"]
SMPL = [0, 0, 1, 8, 15, 0, 8, 8]             # la fila SMPL usa otros: sample del paso, sample del acento y, en el lugar 6, la afinacion


def preset(k):
    return [k] + list(PRESETS[k][1:])


def kit(**ch):
    """Los 128 bytes de sonidos. KICK="KICK DEEP" cambia el de una fila; SMPL=("BASS", "ORCH HIT", 8) elige samples."""
    names = [p[0] for p in PRESETS]
    rows = [preset(names.index(ch[r]) if r in ch and r != "SMPL" else k) for k, r in enumerate(ROWS)]
    rows[7] = list(SMPL)
    if "SMPL" in ch:
        a, b, p = ch["SMPL"]
        rows[7][1], rows[7][2], rows[7][6] = SAMPLES.index(a), SAMPLES.index(b), p
    assert set(ch) <= set(ROWS), ch
    return sum(rows, [])


def len_rate():
    """Entradas por cuadro x 32 segun el largo: 8 = una por cuadro, cada 4 puntos el doble o la mitad."""
    return [round(32 * 2 ** ((8 - k) / 4)) for k in range(16)]


def pitch_mul():
    """Factor x 64 del periodo: dos semitonos por punto."""
    return [round(64 * 2 ** ((8 - k) / 6)) for k in range(16)]


# ------------------------------------------------------------ samples DPCM
DMC_CLK = [428, 380, 340, 320, 286, 254, 226, 214, 190, 160, 142, 128, 106, 84, 72, 54]
SAMPLES = ["KICK", "SNARE", "BASS", "ORCH HIT", "VOICE HEY", "GLASS", "TIMBALE", "SCRATCH"]
RATE = [15, 15, 12, 13, 13, 15, 13, 13]


def dpcm(x):
    """Onda -1..1 a 1 bit delta, con largo 16n+1 bytes."""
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
    """Kick '909 Punch' y snare '909' con las formulas del Drum Synth de Bottle Beats mini; el resto, sintesis propia."""
    rng = np.random.default_rng(7)
    env = lambda t, d: np.exp(-t / d)

    def time(k, sec):
        fs = CPU / DMC_CLK[RATE[k]]
        t = np.arange(int(fs * sec)) / fs
        return fs, t, np.clip((sec - t) / 0.03, 0, 1)

    def sine(f, fs):
        return np.sin(2 * np.pi * np.cumsum(f) / fs)

    fs, t, end = time(0, 0.17)
    kick = 0.9 * np.tanh(2.2 * sine(50 + 250 * np.exp(-t / 0.022), fs) * env(t, 0.10)) * end
    fs, t, end = time(1, 0.16)
    tone = np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 220 * 1.62 * t)
    noise = np.convolve(rng.standard_normal(len(t)), np.ones(3) / 3, "same")
    snare = 0.85 * np.tanh(0.8 * tone * env(t, 0.05) + 1.3 * noise * env(t, 0.055)) * end
    # bajo: diente de sierra en Do 2 con un filtro que se cierra
    fs, t, end = time(2, 0.34)
    f0 = 65.41
    bass = sum(np.sin(2 * np.pi * f0 * k * t) / k * np.exp(-t * k * 1.6) for k in range(1, 22))
    bass = 0.85 * np.tanh(1.5 * bass) * end * np.clip(t / 0.002, 0, 1)
    # golpe de orquesta: acorde de Do menor en tres octavas, bronces y cuerdas algo desafinados, y un timbal
    fs, t, end = time(3, 0.36)
    orch = np.zeros(len(t))
    for f, g in ((65.4, 1), (130.8, 1), (155.6, .7), (196, .8), (261.6, .8), (311.1, .5), (392, .4)):
        for d in (.996, 1.005):
            orch += g * sum(np.sin(2 * np.pi * f * d * k * t + k) / k * np.exp(-t * k * 1.2) for k in range(1, 9) if f * k < 4000)
    orch = orch / np.abs(orch).max() * 1.6 * env(t, 0.16) + 0.5 * rng.standard_normal(len(t)) * env(t, 0.012)
    orch = 0.9 * np.tanh(orch) * end * np.clip(t / 0.003, 0, 1)
    # voz "hey": pulso glotal por formantes que van de la E a la I, con una H soplada al principio
    fs, t, end = time(4, 0.34)
    x = np.clip((t - 0.10) / 0.16, 0, 1)
    pitch = 185 - 45 * np.clip(t / 0.34, 0, 1) + 12 * np.sin(np.pi * np.clip(t / 0.15, 0, 1))
    ph = np.cumsum(pitch) / fs
    glot = np.diff(np.where(ph % 1 < .6, np.sin(np.pi * (ph % 1) / .6) ** 2, 0), prepend=0) * 6
    src = glot * np.clip((t - 0.035) / 0.02, 0, 1) + 0.25 * rng.standard_normal(len(t)) * np.exp(-((t - 0.02) / 0.02) ** 2)
    hey = np.zeros(len(t))
    for a, b, bw, g in ((560, 330, 80, 1), (1800, 2200, 120, .7), (2500, 2900, 170, .35)):
        y1 = y2 = 0.0
        r = np.exp(-np.pi * bw / fs)
        c = 2 * r * np.cos(2 * np.pi * (a + (b - a) * x) / fs)
        for i in range(len(t)):
            y = src[i] * (1 - r) + c[i] * y1 - r * r * y2
            hey[i] += g * y
            y1, y2 = y, y1
    hey = 0.9 * np.tanh(1.8 * hey / np.abs(hey).max()) * end
    # botella golpeada: parciales de vidrio
    fs, t, end = time(5, 0.17)
    glass = sum(g * np.sin(2 * np.pi * f * t) * env(t, d) for f, g, d in ((1180, 1, .07), (2790, .55, .04), (4630, .3, .02)))
    glass = 0.62 * np.tanh(glass) * end
    fs, t, end = time(6, 0.22)
    timb = sine(330 + 120 * env(t, .012), fs) * env(t, .08) + .5 * np.sin(2 * np.pi * 536 * t) * env(t, .05) + .3 * np.sin(2 * np.pi * 905 * t) * env(t, .03)
    timb = 0.9 * np.tanh(1.5 * timb + .5 * rng.standard_normal(len(t)) * env(t, .006)) * end
    # vinilo: ida y vuelta
    fs, t, end = time(7, 0.24)
    speed = np.abs(np.sin(2 * np.pi * t / 0.24)) * np.where(t < .12, 1, .75)
    scr = np.sin(2 * np.pi * np.cumsum(120 + 1500 * speed) / fs) + .6 * np.sin(2 * np.pi * np.cumsum(180 + 2350 * speed) / fs)
    scr = 0.8 * np.tanh(1.4 * (scr + .35 * rng.standard_normal(len(t))) * np.sqrt(speed)) * end
    return [dpcm(s) for s in (kick, snare, bass, orch, hey, glass, timb, scr)]
