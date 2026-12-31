"""Las 17 canciones demo del ROM.

Baterias: 'x' = paso, 'X' = paso con acento.
Melodia: 16 celdas separadas por espacios:
    .            vacio          =            nota OFF
    C3:1         nota:instrumento (0-F)       C3:1/A37   con efecto (letra + 2 hex)
Instrumento: ATTACK DECAY SUST VOLUME DUTY SWEEP VIBRATO DETUNE
drums: sonidos de bateria distintos a los de fabrica (ver tools/drums.py)
"""
LANES = ["KICK", "SNAR", "HATC", "HATO", "CLAP", "TOM", "PERC", "SMPL"]
LANES2 = ["RIM", "COWB", "CONH", "CONL", "SHAK", "CRSH", "RIDE", "CLAV"]

# ---------------------------------------------------------------- 1. Techno
# Bateria, estructura y riff (C3 . D#2 . C3 C3 D#3 D#3) de "Demo - Techno" de Bottle Beats mini
T_RIFF = "C3:1/D00 . D#2:1/D01 . C3:1/D02 C3:1/D01 D#3:1/D02 D#3:1/D00 "
T_RIFF2 = "C3:1/D02 . D#2:1/D02 . C3:1/D01 C3:1/D02 D#3:1/D01 D#3:1/D02 "
T_BASS = ". . C1:0 . . . C1:0 . . . C1:0 . . . C1:0 D#1:0"
T_STAB = ". . . C4:2/A37 . . C4:2/A37 . . . . D#4:2/A47 . . . ."
TECHNO = dict(name="TECHNO", bpm=130, swing=0, inst=[
    [0, 9, 10, 15, 2, 0, 0, 0], [0, 4, 2, 10, 1, 0, 0, 0], [0, 5, 0, 10, 2, 0, 0, 1], [0, 3, 0, 7, 0, 0, 0, 0],
    [3, 11, 8, 8, 0, 4, 2, 0], [0, 7, 0, 9, 3, 0, 0, 0], [6, 12, 6, 7, 2, 6, 3, 2], [0, 2, 0, 10, 0, 0, 0, 0]],
    patterns=[
    dict(KICK="X...X...X...X...", HATC="..x...x...x...x.", PERC="............x...",
         SYN1=T_RIFF * 2),
    dict(KICK="X...X...X...X...", CLAP="....X.......X...", HATO="..x...x...x...x.", HATC="xx.x.x..x..x.x.x",
         PERC="...x......x.....", SNAR=".............x.x", BASS=T_BASS, SYN1=T_RIFF * 2),
    dict(KICK="X...X...X...X.x.", CLAP="....X.......X...", HATO="..x...x...x...x.", HATC="xx.x.x..x..x.x.x",
         PERC="x..x..x...x..x..", SNAR=".............x.x", BASS=T_BASS, SYN1=T_RIFF2 * 2, SYN2=T_STAB),
    dict(HATO="X...............", CLAP="....X.......X...", HATC="xxxxxxxxxxxxxxxx", SNAR="........xxxxXXXX",
         SMPL="x...............", BASS="C1:0 . . . . . . . = . . . . . . .", SYN1=T_RIFF2 * 2,
         SYN2="C4:3 D#4:3 G4:3 C5:3 D#4:3 G4:3 C5:3 D#5:3 C4:3 D#4:3 G4:3 C5:3 D#4:3 G4:3 C5:3 D#5:3"),
    dict(CLAP="....x.......x...", PERC="x.x.x.x.x.x.x.x.", HATC="..x...x...x...x.",
         BASS="C1:0 . . . . . . . G#1:0/S10 . . . . . A#1:0/S10 .",
         SYN1="C4:4/A37 . . . . . . . G#3:4/A47 . . . . . A#3:4/A47 .",
         SYN2="C4:3/N05 . C4:3/P08 . C4:3/N05 . . C4:3/N06 . C4:3/N05 . C4:3/P08 C4:3/N05 . C4:3/N07 ."),
    dict(KICK="X...X...X...X...", SMPL="x...x...x...x...", CLAP="....X.......X...", HATO="..X...X...X...X.",
         HATC="xxxxxxxxxxxxxxxx", PERC="...x..x...x..x..", SNAR=".......x.....x.x",
         BASS=". C1:0 C1:0 C1:0 . C1:0 C1:0 C1:0 . G#0+:0 G#0+:0 G#0+:0 . A#0+:0 A#0+:0 D#1:0",
         SYN1=T_RIFF2 * 2, SYN2="C4:2/A37 . . C4:2/A37 . . C4:2/A37 . G#3:2/A47 . . G#3:2/A47 . A#3:2/A47 . ."),
    ], order=[1, 1, 1, 1, 2, 2, 2, 4, 2, 2, 3, 3, 3, 3, 3, 4, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 3, 3, 2, 2, 1, 1])

# ---------------------------------------------------------------- 2. Drum n Bass
# Bateria, estructura y riff en ciclo de 6 pasos (C#3 . F3 . . F2) de "Demo - Drum n Bass"
D_RIFF = "C#3:1 . F3:1 . . F2:1 C#3:1 . F3:1 . . F2:1 C#3:1 . F3:1 ."
D_ECHO = ". . . C#4:3 . F4:3 . . F3:3 C#4:3 . F4:3 . . F3:3 C#4:3"
D_PAD = "C#4:4/A47 . . . . . . . . . . . . . . ."
D_PAD2 = "A#3:4/A37 . . . . . . . F3:4/A37 . . . . . . ."
DNB = dict(name="DRUMBASS", bpm=174, swing=0, inst=[
    [0, 11, 11, 15, 2, 0, 0, 0], [0, 6, 2, 9, 1, 0, 0, 0], [0, 4, 0, 9, 2, 0, 0, 0], [0, 5, 0, 4, 1, 0, 0, 1],
    [7, 12, 7, 6, 2, 5, 2, 1], [0, 8, 5, 10, 0, 3, 3, 0], [2, 10, 6, 7, 2, 0, 4, 0], [0, 2, 0, 8, 0, 0, 0, 0]],
    patterns=[
    dict(HATC="X.x.X.x.X.x.X.x.", PERC="..x...x...x...x.", TOM=".......x.x......", SYN1=D_RIFF, SYN2=D_PAD),
    dict(KICK="X.........X.....", SMPL="x.........x.....", SNAR="....X..x.x..X.x.", HATC="X.x.X.x.X.x.X.xx",
         HATO="..x.......x.....", BASS="C#1:0 . . . . . C#1:0 . . . F1:0/S20 . . . C#1:0/S20 .",
         SYN1=D_RIFF, SYN2=D_ECHO),
    dict(KICK="X......x..X.....", SMPL="x.........x.....", SNAR="....X.x.....X.xx", HATC="XxxxXxxxXxxxXxxx",
         HATO="X...............", PERC="..x...x...x...x.",
         BASS="A#1:0 . . . . . A#1:0 . . . G#1:0/S20 . . F1:0/S20 . .", SYN1=D_RIFF, SYN2=D_PAD2),
    dict(KICK="X...............", SNAR="....X.x.....x.XX", TOM="........XXXXXX..", HATC="X.x.X.x.X.......",
         BASS="C#1:0 . . . = . . . . . . . . . . .",
         SYN1="C#5:2 G#4:2 F4:2 C#4:2 G#4:2 F4:2 C#4:2 G#3:2 F4:2 C#4:2 G#3:2 F3:2 C#4:2 G#3:2 F3:2 C#3:2"),
    dict(HATO="X...............", HATC="X.x.X.x.X.x.X.x.", PERC="..x...x...x...x.", TOM="...x...x.x....x.",
         BASS="C#1:0/V42 . . . . . . . F1:0/S08 . . . . . . .",
         SYN1="C#4:6 . . F4:6 . . G#4:6 . . . A#4:6/S20 . G#4:6/S20 . F4:6 .", SYN2=D_PAD),
    dict(KICK="X.........X..x..", SMPL="x.........x.....", SNAR=".x..X..x.x..X.x.", HATC="XxxxXxxxXxxxXxxx",
         HATO="..x.......x.....", PERC="..x...x...x...x.",
         BASS="C#1:0 . C#1:0 . . C#2:0/S30 . C#1:0 . . F1:0 . G#1:0/S20 . F1:0/S20 .",
         SYN1="C#5:5 . . C#5:5 . . B4:5 . G#4:5 . . F4:5 . . G#4:5 .", SYN2=D_RIFF.replace(":1", ":3")),
    ], order=[1, 1, 1, 4, 2, 2, 2, 3, 2, 2, 3, 4, 5, 5, 5, 5, 6, 6, 6, 3, 6, 6, 6, 4, 2, 3, 2, 3, 5, 5, 1, 1])


# ---------------------------------------------------------------- 3. Chiptune
def bs(a, b):
    """Bajo saltarin en corcheas: raiz y octava, dos acordes por patron."""
    up = lambda n: n[:-1] + str(int(n[-1]) + 1)
    return " ".join(f"{n}:0 . {up(n)}:0 . {n}:0 . {up(n)}:0 ." for n in (a, b))


def ar(a, fa, b, fb, i=2):
    return " ".join(f"{n}:{i}/A{f} . {n}:{i}/A{f} . . {n}:{i}/A{f} . ." for n, f in ((a, fa), (b, fb)))


CH_D = dict(KICK="X.....x.X.....x.", SNAR="....X.......X...", HATC="x.x.x.x.x.x.x.x.", HATO="..x.......x.....")
CHIP = dict(name="BOTTLEQ", bpm=150, swing=0, inst=[
    [0, 8, 6, 15, 2, 0, 0, 0], [0, 10, 9, 11, 2, 0, 3, 0], [0, 6, 2, 8, 1, 0, 0, 0], [0, 5, 0, 7, 2, 0, 0, 1],
    [0, 7, 3, 9, 0, 0, 0, 0], [0, 10, 8, 10, 1, 0, 4, 0], [4, 12, 8, 6, 2, 0, 2, 0], [0, 3, 0, 9, 0, 2, 0, 0]],
    patterns=[
    dict(HATC="x.x.x.x.x.x.x.x.", BASS=bs("A1", "F1"), SYN2=ar("A3", "37", "F3", "47")),
    dict(HATC="x.x.x.x.x.x.x.x.", SNAR="............xxXX", BASS=bs("C1", "G1"), SYN2=ar("C4", "47", "G3", "47")),
    dict(CH_D, BASS=bs("A1", "F1"), SYN2=ar("A3", "37", "F3", "47"),
         SYN1="E5:1 . . D5:1 C5:1 . D5:1 . A4:1 . . C5:1 . . D5:1 ."),
    dict(CH_D, BASS=bs("C1", "G1"), SYN2=ar("C4", "47", "G3", "47"),
         SYN1="E5:1 . . G5:1 E5:1 . D5:1 . B4:1 . D5:1 . G4:1 . A4:1 B4:1"),
    dict(CH_D, BASS=bs("A1", "F1"), SYN2=ar("A3", "37", "F3", "47"),
         SYN1="C5:1 . . E5:1 A5:1 . G5:1 . F5:1 . . E5:1 C5:1 . D5:1 ."),
    dict(CH_D, SNAR="....X.......X.xx", BASS=bs("C1", "G1"), SYN2=ar("C4", "47", "G3", "47"),
         SYN1="E5:1 . D5:1 . C5:1 . E5:1 . D5:1/V44 . . . . . = ."),
    dict(KICK="X...X...X...X...", SNAR="....X.......X...", HATC="xxxxxxxxxxxxxxxx", HATO="..x...x...x...x.",
         BASS=bs("F1", "G1"), SYN2=ar("F4", "47", "G4", "47", 3),
         SYN1="A5:5 . G5:5 F5:5 . . C5:5 . B5:5 . A5:5 G5:5 . . D5:5 ."),
    dict(KICK="X...X...X...X.X.", SNAR="....X.......XxXx", HATC="xxxxxxxxxxxxxxxx", HATO="..x...x...x.....",
         BASS=bs("A1", "E1"), SYN2=ar("A4", "37", "E4", "47", 3),
         SYN1="C6:5 . . B5:5 A5:5 . E5:5 . G#5:5 . E5:5 . B4:5 . D5:5/S10 ."),
    ], order=[1, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 7, 8, 1, 2, 3, 4, 5, 6, 7, 8, 7, 8])

# ---------------------------------------------------------------- 4. Electro / synthwave
E_B = lambda n: f"{n}:0 . {n}:0 {n}:0 . {n}:0 {n}:0 . {n}:0 . {n}:0 {n}:0 . {n}:0 {n}:0 ."
E_D = dict(KICK="X.....x...X.....", SMPL="x...X.....x.X...", CLAP="....X.......X...", HATC="xxxxxxxxxxxxxxxx",
           PERC=".......x......x.")
ELECTRO = dict(name="MIDNIGHT", bpm=112, swing=5, inst=[
    [0, 7, 5, 15, 2, 0, 0, 0], [1, 10, 9, 10, 1, 0, 4, 0], [0, 6, 0, 4, 1, 0, 0, 1], [5, 12, 9, 6, 2, 8, 2, 2],
    [0, 4, 0, 8, 0, 0, 0, 0], [0, 9, 4, 9, 3, 6, 3, 0], [0, 5, 0, 7, 2, 0, 0, 0], [0, 3, 0, 9, 1, 0, 0, 0]],
    patterns=[
    dict(HATC="x...x...x...x...", SMPL="x...............", BASS="D1:0 . . . . . . . . . . . . . . .",
         SYN2="D4:3/A37 . . . . . . . . . . . . . . ."),
    dict(HATC="x.x.x.x.x.x.x.x.", SNAR="............x.XX", BASS="A#1:0 . . . . . . . C1:0 . . . . . . .",
         SYN2="A#3:3/A47 . . . . . . . C4:3/A47 . . . . . . ."),
    dict(E_D, BASS=E_B("D1"), SYN2="D4:3/A37 . . . . . . . . . . . . . . .",
         SYN1="D4:4 A4:4 D5:4 F4:4 A4:4 D5:4 F4:4 A4:4 D4:4 A4:4 D5:4 F4:4 A4:4 D5:4 E5:4 F5:4"),
    dict(E_D, BASS="A#1:0 . A#1:0 A#1:0 . A#1:0 A#1:0 . C1:0 . C1:0 C1:0 . C1:0 C1:0 .", SYN2="A#3:3/A47 . . . . . . . C4:3/A47 . . . . . . .",
         SYN1="D4:4 F4:4 A#4:4 D5:4 F4:4 A#4:4 D5:4 F5:4 C4:4 E4:4 G4:4 C5:4 E4:4 G4:4 C5:4 E5:4"),
    dict(E_D, BASS=E_B("D1"), SYN1="A4:1 . . . D5:1 . . E5:1 F5:1 . . E5:1 . . D5:1 .",
         SYN2=". . A4:2 . . . D5:2 . . E5:2 F5:2 . . E5:2 . . "),
    dict(E_D, SNAR=".............xXX", BASS="A#1:0 . A#1:0 A#1:0 . A#1:0 A#1:0 . C1:0 . C1:0 C1:0 . C1:0 C1:0 .",
         SYN1="D5:1 . . C5:1 . . A#4:1 . C5:1 . . G4:1/S08 . . E4:1/S08 .",
         SYN2=". . D5:2 . . C5:2 . . A#4:2 . C5:2 . . G4:2 . ."),
    dict(E_D, HATO="..x...x...x...x.", BASS=E_B("F1"), SYN1="A5:5 . . F5:5 . . C5:5 . A5:5 . G5:5 . F5:5 . E5:5 .",
         SYN2="F4:3/A47 . . . . . . . . . . . . . . ."),
    dict(E_D, SNAR="..........x.xxXX", HATO="..x...x...x...x.",
         BASS="A#1:0 . A#1:0 A#1:0 . A#1:0 A#1:0 . A1:0 . A1:0 A1:0 . A1:0 A1:0 .",
         SYN1="D5:5 . . F5:5 . . A#5:5 . A5:5/V34 . . . . . C#5:5/S10 .",
         SYN2="A#3:3/A47 . . . . . . . A3:3/A47 . . . . . . ."),
    ], order=[1, 2, 1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 7, 8, 7, 8, 1, 2, 3, 4, 5, 6, 7, 8, 7, 8, 1, 2])

# ---------------------------------------------------------------- 5. Acid (La menor)
A_L1 = "A2:1/D00 A2:1/D01 A3:1/S30 A2:1/D02 . C3:1/D01 A2:1/D00 G3:1/S28 A2:1/D02 . A3:1/D01 A2:1/S30 E3:1/D02 . G2:1/D01 G#2:1/D00"
A_L2 = "A2:1/D02 A3:1/S40 A2:1/D01 C4:1/S30 A2:1/D02 . E3:1/D01 A3:1/S28 A2:1/D02 G3:1/S30 A2:1/D01 . D#3:1/D02 E3:1/S18 G3:1/D01 A3:1/D02"
A_B = ". . A1:0 . . . A1:0 . . . A1:0 . . . A1:0 G1:0"
ACID = dict(name="ACID", bpm=138, swing=0, inst=[
    [0, 7, 6, 15, 2, 0, 0, 0], [0, 5, 3, 10, 1, 0, 0, 0], [0, 5, 0, 9, 2, 0, 0, 1], [0, 3, 0, 7, 0, 0, 0, 0],
    [8, 13, 8, 7, 2, 5, 2, 2], [0, 9, 5, 9, 1, 0, 3, 0], [0, 6, 0, 8, 0, 3, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(KICK="X...X...X...X...", SYN1=A_L1),
    dict(KICK="X...X...X...X...", HATO="..x...x...x...x.", HATC="x..xx..xx..xx..x", CLAP="....X.......X...", BASS=A_B, SYN1=A_L1),
    dict(KICK="X...X...X...X..x", HATO="..X...X...X...X.", HATC="xx.xxx.xxx.xxx.x", CLAP="....X.......X...",
         PERC="..x..x..x..x..x.", BASS=A_B, SYN1=A_L2,
         SYN2=". . . A3:2/A37 . . A3:2/A37 . . . . G3:2/A47 . . . ."),
    dict(HATC="x.x.x.x.xxxxxxxx", SNAR="x...x...x.x.xXXX", SMPL="x...............", SYN1=A_L2,
         SYN2="A4:3/R04 . . . C5:3/R04 . . . E5:3/R03 . . . A5:3/R02 . . ."),
    dict(HATC="..x...x...x...x.", CLAP="............x...", BASS="A1:0 . . . . . . . F1:0/S10 . . . G1:0/S10 . . .",
         SYN1="A4:5 . . C5:5 . . E5:5 . . . C5:5 . D5:5/S10 . . .", SYN2="A3:4/A37 . . . . . . . F3:4/A47 . . . G3:4/A47 . . ."),
    dict(KICK="X...X...X...X...", SMPL="x...x...x...x...", HATO="..X...X...X...X.", HATC="xxxxxxxxxxxxxxxx",
         CLAP="....X.......X..x", PERC="...x..x....x..x.", BASS=". A1:0 A1:0 A1:0 . A1:0 A1:0 A1:0 . F1:0 F1:0 F1:0 . G1:0 G1:0 G1:0",
         SYN1=A_L2, SYN2="A4:2/A37 . . A4:2/A37 . . A4:2/A37 . F4:2/A47 . . F4:2/A47 G4:2/A47 . G4:2/A47 ."),
    ], order=[1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 6, 6, 6, 6, 5, 5, 5, 4, 6, 6, 6, 6, 3, 3, 2, 1])


# ---------------------------------------------------------------- 6. House (Do menor: Cm, G#, Fm, G)
def hs(a, fa, b, fb, i=2):
    """Acordes cortados a contratiempo, dos por patron."""
    c = lambda n, f: f". . {n}:{i}/A{f} {n}:{i}/A{f} . . {n}:{i}/A{f} ."
    return c(a, fa) + " " + c(b, fb)


def hb(a, b):
    return " ".join(f"{n}:0 . . {n}:0 . . {n}:0 ." for n in (a, b))


H_D = dict(KICK="X...X...X...X...", CLAP="....X.......X...", HATO="..x...x...x...x.", HATC="xx.xxx.xxx.xxx.x")
HOUSE = dict(name="HOUSE", bpm=124, swing=4, inst=[
    [0, 8, 5, 15, 2, 0, 0, 0], [0, 9, 7, 10, 1, 0, 3, 0], [0, 5, 0, 10, 2, 0, 0, 1], [6, 12, 8, 7, 2, 7, 2, 2],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 8, 4, 10, 2, 0, 4, 0], [0, 3, 0, 7, 1, 0, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(KICK="X...X...X...X...", HATC="..x...x...x...x.", SYN2=hs("C4", "37", "G#3", "47")),
    dict(KICK="X...X...X...X.x.", HATC="..x...x...x...x.", PERC=".......x......x.", SYN2=hs("F4", "37", "G4", "47")),
    dict(H_D, BASS=hb("C1", "G#1"), SYN2=hs("C4", "37", "G#3", "47")),
    dict(H_D, PERC=".......x..x...x.", BASS=hb("F1", "G1"), SYN2=hs("F4", "37", "G4", "47")),
    dict(H_D, BASS=hb("C1", "G#1"), SYN2=hs("C4", "37", "G#3", "47"),
         SYN1="G4:1 . . C5:1 . . D#5:1 . . D5:1 . C5:1 . . D#5:1 ."),
    dict(H_D, PERC=".......x..x...x.", BASS=hb("F1", "G1"), SYN2=hs("F4", "37", "G4", "47"),
         SYN1="F5:1 . . D#5:1 . . C5:1 . D5:1 . . B4:1 . . G4:1 ."),
    dict(HATC="x.x.x.x.x.x.x.x.", CLAP="............x...", BASS="C1:0 . . . . . . . G#1:0 . . . . . . .",
         SYN1="C5:5 . G4:5 . D#5:5 . C5:5 . G#4:5 . C5:5 . D#5:5 . G#5:5 .", SYN2="C4:3/A37 . . . . . . . G#3:3/A47 . . . . . . ."),
    dict(HATC="xxxxxxxxxxxxxxxx", SNAR="....x...x.x.xxXX", BASS="F1:0 . . . . . . . G1:0 . . . = . . .",
         SYN1="F5:5 . G#4:5 . C5:5 . F5:5 . G5:5 . D5:5 . B4:5 . G4:5 .", SYN2="F4:3/A37 . . . . . . . G4:3/A47 . . . . . . ."),
    ], order=[1, 2, 1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 7, 8, 5, 6, 5, 6, 3, 4, 7, 8, 5, 6, 5, 6, 3, 4])


# ---------------------------------------------------------------- 7. Cumbia (La menor)
def cb(*ch):
    """Bajo de cumbia: raiz larga, tercera y quinta. Un acorde por medio compas."""
    return " ".join(f"{r}:0 . . . {t}:0 . {q}:0 ." for r, t, q in ch)


def ck(*ch):
    """Teclado a contratiempo."""
    return " ".join(f". . {n}:2/A{f} . . . {n}:2/A{f} ." for n, f in ch)


AM, DM, E7, FM, GM, CM = (("A1", "C2", "E2"), ("D1", "F1", "A1"), ("E1", "G#1", "B1"), ("F1", "A1", "C2"),
                          ("G1", "B1", "D2"), ("C1", "E1", "G1"))
AK, DK, EK, FK, GK, CK = (("A3", "37"), ("D4", "37"), ("E4", "47"), ("F4", "47"), ("G3", "47"), ("C4", "47"))
C_D = dict(KICK="X.......X.......", HATC="X.xxX.xxX.xxX.xx", PERC="x...x...x...x...", TOM="......x.......xx", SNAR="....x.......x...")
CUMBIA = dict(name="CUMBIA", bpm=98, swing=2, inst=[
    [0, 9, 6, 15, 2, 0, 0, 0], [0, 10, 8, 11, 1, 0, 4, 0], [0, 4, 0, 10, 2, 0, 0, 0], [0, 5, 2, 8, 0, 0, 3, 1],
    [0, 7, 3, 9, 3, 0, 0, 0], [0, 10, 9, 10, 2, 0, 5, 0], [0, 3, 0, 8, 0, 0, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(HATC="X.xxX.xxX.xxX.xx", PERC="x...x...x...x...", SYN2=ck(AK, AK)),
    dict(HATC="X.xxX.xxX.xxX.xx", PERC="x...x...x...x...", TOM="........x.x.xxXX", BASS=cb(E7, E7), SYN2=ck(EK, EK)),
    dict(C_D, BASS=cb(AM, AM), SYN2=ck(AK, AK), SYN1="E5:1 . . E5:1 D5:1 . C5:1 . A4:1 . . C5:1 . . E5:1 ."),
    dict(C_D, BASS=cb(DM, DM), SYN2=ck(DK, DK), SYN1="F5:1 . . F5:1 E5:1 . D5:1 . A4:1 . . D5:1 . . F5:1 ."),
    dict(C_D, BASS=cb(E7, E7), SYN2=ck(EK, EK), SYN1="E5:1 . . D5:1 B4:1 . G#4:1 . E4:1 . G#4:1 . B4:1 . D5:1 ."),
    dict(C_D, TOM="......x...x.xxXX", BASS=cb(AM, AM), SYN2=ck(AK, AK), SYN1="C5:1 . . B4:1 A4:1/V34 . . . . . = . . . . ."),
    dict(C_D, CLAP="....X.......X...", BASS=cb(FM, GM), SYN2=ck(FK, GK), SYN1="A5:5 . F5:5 . C5:5 . F5:5 . B5:5 . G5:5 . D5:5 . G5:5 ."),
    dict(C_D, CLAP="....X.......X...", BASS=cb(CM, E7), SYN2=ck(CK, EK), SYN1="G5:5 . E5:5 . C5:5 . E5:5 . G#5:5 . E5:5 . B4:5 . D5:5 ."),
    ], order=[1, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 7, 8, 3, 4, 5, 6, 1, 2, 7, 8, 3, 4, 5, 6])

# ---------------------------------------------------------------- 8. Jefe final (Mi menor)
B_G = lambda a, b: " ".join([f"{a}:0"] * 3 + ["."] + [f"{a}:0"] * 2 + [".", f"{a}:0"] + [f"{b}:0"] * 3 + ["."] + [f"{b}:0"] * 2 + [".", f"{b}:0"])
B_C = lambda a, fa, b, fb: f"{a}:2/A{fa} . . {a}:2/A{fa} . . {a}:2/A{fa} . {b}:2/A{fb} . . {b}:2/A{fb} . . {b}:2/A{fb} ."
B_D = dict(KICK="X.x.X.x.X.x.X.x.", SNAR="....X.......X...", HATC="x.x.x.x.x.x.x.x.")
BOSS = dict(name="BOSS", bpm=168, swing=0, inst=[
    [0, 6, 5, 15, 2, 0, 0, 0], [0, 10, 9, 11, 1, 0, 3, 0], [0, 6, 2, 9, 2, 0, 0, 1], [0, 4, 0, 9, 0, 0, 0, 0],
    [0, 7, 3, 10, 0, 2, 0, 0], [0, 11, 10, 11, 2, 0, 5, 0], [0, 5, 0, 7, 1, 0, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(SMPL="x.......x.....x.", TOM="....x.x.....x.xx", BASS=B_G("E1", "E1"), SYN2=B_C("E3", "37", "E3", "37")),
    dict(SMPL="x.......x.....x.", TOM="....x.x.....x.xx", SNAR="........x.x.xXXX", BASS=B_G("C1", "D1"), SYN2=B_C("C4", "47", "D4", "47")),
    dict(B_D, HATO="X...............", BASS=B_G("E1", "E1"), SYN2=B_C("E3", "37", "E3", "37"),
         SYN1="E5:1 . B4:1 . E5:1 F#5:1 G5:1 . F#5:1 . E5:1 . D5:1 . B4:1 ."),
    dict(B_D, BASS=B_G("C1", "D1"), SYN2=B_C("C4", "47", "D4", "47"),
         SYN1="C5:1 . E5:1 . G5:1 . E5:1 . F#5:1 . D5:1 . A4:1 . D5:1 ."),
    dict(B_D, SNAR="....X.......X.XX", BASS=B_G("A1", "B1"), SYN2=B_C("A3", "37", "B3", "47"),
         SYN1="A5:1 . G5:1 E5:1 . . C5:1 . B4:1 . D#5:1 . F#5:1 . B5:1/S20 ."),
    dict(KICK="X.....x.X.....x.", SNAR="........X.......", HATO="X.......x.......", HATC="..x.x.x...x.x.x.",
         BASS="E1:0 . . . . . . . C1:0 . . . . . . .", SYN1="B5:5 . . . G5:5 . . . E5:5 . . . G5:5/S10 . . .",
         SYN2="E4:6 G4:6 B4:6 E5:6 G4:6 B4:6 E5:6 G5:6 C4:6 E4:6 G4:6 C5:6 E4:6 G4:6 C5:6 E5:6"),
    dict(KICK="X.....x.X.....x.", SNAR="........X...x.xX", HATO="X.......x.......", HATC="..x.x.x...x.....",
         BASS="G1:0 . . . . . . . B1:0 . . . . . . .", SYN1="D6:5 . . . B5:5 . . . A5:5 . . . F#5:5/S10 . . .",
         SYN2="G3:6 B3:6 D4:6 G4:6 B3:6 D4:6 G4:6 B4:6 B3:6 D#4:6 F#4:6 B4:6 D#4:6 F#4:6 B4:6 D#5:6"),
    dict(KICK="XxxxXxxxXxxxXxxx", SNAR="....X.......X...", HATC="x.x.x.x.x.x.x.x.", SMPL="x.......x.......",
         BASS=B_G("E1", "F1"), SYN2=B_C("E4", "37", "F4", "47"),
         SYN1="E5:4 G5:4 B5:4 E6:4 B5:4 G5:4 E5:4 B4:4 F5:4 A5:4 C6:4 F6:4 C6:4 A5:4 F5:4 C5:4"),
    ], order=[1, 1, 1, 2, 3, 4, 3, 5, 3, 4, 3, 5, 6, 7, 6, 7, 8, 8, 3, 4, 3, 5, 6, 7, 6, 7, 8, 8, 1, 2])

# Instrumentos 8 a F, iguales en todas las canciones: sub bass, bajo slap, piano electrico, organo,
# campana, cuerdas, flauta y lead distorsionado
INST2 = [
    [0, 13, 12, 15, 2, 0, 0, 0], [0, 5, 3, 15, 1, 0, 0, 0], [0, 9, 3, 11, 2, 0, 1, 1], [0, 15, 13, 8, 1, 0, 2, 0],
    [0, 10, 0, 10, 2, 0, 0, 0], [6, 14, 10, 8, 1, 0, 2, 2], [3, 12, 11, 10, 2, 0, 4, 0], [0, 12, 10, 11, 0, 0, 3, 1]]


def ph(i, text):
    """Frase con un solo instrumento: 'E5 . D5/V34 =' -> 'E5:1 . D5:1/V34 ='."""
    return " ".join(t if t in ".=" else t.replace("/", f":{i}/") if "/" in t else f"{t}:{i}" for t in text.split())


# ---------------------------------------------------------------- 9. Reggaeton (La menor: Am F C G)
def rb(r, f):
    return ph(8, f"{r} . . {r} . . {r} . {r} . . {r} . . {f} .")


def rk(n, f):
    return ph("A", f". . . {n}/A{f} . . {n}/A{f} . . . . {n}/A{f} . . {n}/A{f} .")


R_D = dict(KICK="X...X...X...X...", SNAR="...x..X....x..X.", HATC="x.x.x.x.x.x.x.x.")
R_C = dict(R_D, HATO="..x...x...x...x.", PERC="x..x..x.x..x..x.", SMPL="x.......x.......")
REGGAETON = dict(name="PERREO", bpm=94, swing=0, inst=[
    [0, 9, 8, 15, 2, 0, 0, 0], [0, 9, 4, 10, 1, 0, 2, 0], [0, 5, 0, 9, 2, 0, 0, 1], [1, 10, 8, 10, 1, 0, 3, 0],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 10, 8, 10, 2, 0, 4, 0], [0, 6, 0, 8, 2, 0, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(HATC="x.x.x.x.x.x.x.x.", SYN2=rk("A3", "37"), SYN1=ph("C", "A4 . . C5 . . E5 . D5 . . C5 . . A4 .")),
    dict(HATC="x.x.x.x.x.x.x.x.", SNAR="............x.XX", SYN2=rk("F3", "47"), SYN1=ph("C", "A4 . . C5 . . F5 . E5 . . C5 . . A4 .")),
    dict(R_D, BASS=rb("A1", "E1"), SYN2=rk("A3", "37"), SYN1=ph("C", "A4 . . C5 . . E5 . D5 . . C5 . . A4 .")),
    dict(R_D, BASS=rb("F1", "C1"), SYN2=rk("F3", "47"), SYN1=ph("C", "A4 . . C5 . . F5 . E5 . . C5 . . A4 .")),
    dict(R_D, BASS=rb("C1", "G1"), SYN2=rk("C4", "47"), SYN1=ph("C", "G4 . . C5 . . E5 . D5 . . C5 . . G4 .")),
    dict(R_D, TOM=".............xXX", BASS=rb("G1", "G1"), SYN2=rk("G3", "47"), SYN1=ph("C", "B4 . . D5 . . G5 . F5 . . D5 . . B4 .")),
    dict(R_C, BASS=rb("A1", "E1"), SYN2=rk("A3", "37"), SYN1=ph(3, "E5 . E5 D5 . . C5 . E5 . . D5 . C5 A4 .")),
    dict(R_C, BASS=rb("F1", "C1"), SYN2=rk("F3", "47"), SYN1=ph(3, "F5 . F5 E5 . . C5 . A4 . . C5 . D5 E5 .")),
    dict(R_C, BASS=rb("C1", "G1"), SYN2=rk("C4", "47"), SYN1=ph(3, "G5 . G5 E5 . . D5 . C5 . . D5 . E5 G5 .")),
    dict(R_C, SNAR="...x..X....x.xXX", BASS=rb("G1", "G1"), SYN2=rk("G3", "47"), SYN1=ph(3, "D5 . D5 B4 . . G4 . B4 . . D5 . B4 G4 .")),
    ], order=[1, 2, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 7, 8, 9, 10, 3, 4, 5, 6, 7, 8, 9, 10])


# ---------------------------------------------------------------- 10. Synthpop de los 80 (Si menor: Bm G D A)
def yb(r):
    """Corcheas en octavas."""
    return ph(0, " ".join([f"{r} . {r[:-1]}{int(r[-1]) + 1} ."] * 4))


def yp(n, f):
    return ph("D", f"{n}/A{f} . . . . . . . . . . . . . . .")


Y_D = dict(KICK="X...X...X...X...", SNAR="....X.......X...", HATC="x.xxx.xxx.xxx.xx")
Y_C = dict(Y_D, CLAP="....X.......X...", HATO="..x...x...x...x.")
SYNTHPOP = dict(name="NEONCITY", bpm=118, swing=0, inst=[
    [0, 7, 5, 15, 1, 0, 0, 0], [0, 10, 9, 10, 1, 0, 3, 1], [0, 6, 0, 9, 2, 0, 0, 0], [1, 10, 9, 10, 0, 0, 3, 0],
    [0, 4, 0, 8, 0, 0, 0, 0], [0, 10, 8, 10, 2, 0, 4, 0], [0, 5, 0, 8, 2, 0, 0, 0], [0, 3, 0, 9, 1, 0, 0, 0]],
    patterns=[
    dict(KICK="X...X...X...X...", BASS=yb("B1"), SYN2=yp("B3", "37")),
    dict(KICK="X...X...X...X...", SNAR="..........x.xxXX", BASS=yb("G1"), SYN2=yp("G3", "47")),
    dict(Y_D, BASS=yb("B1"), SYN2=yp("B3", "37"), SYN1=ph(1, "F#5 . . D5 . . B4 . C#5 . D5 . F#5 . . .")),
    dict(Y_D, BASS=yb("G1"), SYN2=yp("G3", "47"), SYN1=ph(1, "G5 . . D5 . . B4 . D5 . E5 . G5 . . .")),
    dict(Y_D, BASS=yb("D1"), SYN2=yp("D4", "47"), SYN1=ph(1, "A5 . . F#5 . . D5 . E5 . F#5 . A5 . . .")),
    dict(Y_D, TOM="..........x.x.XX", BASS=yb("A1"), SYN2=yp("A3", "47"), SYN1=ph(1, "E5 . . C#5 . . A4 . B4 . C#5 . E5 . . .")),
    dict(Y_C, BASS=yb("B1"), SYN2=yp("B3", "37"), SYN1=ph(3, "B5 . A5 . F#5 . . D5 . . F#5 . A5 . . .")),
    dict(Y_C, BASS=yb("G1"), SYN2=yp("G3", "47"), SYN1=ph(3, "B5 . A5 . G5 . . D5 . . G5 . B5 . . .")),
    dict(Y_C, BASS=yb("D1"), SYN2=yp("D4", "47"), SYN1=ph(3, "A5 . F#5 . D5 . . F#5 . . A5 . D6 . . .")),
    dict(Y_C, SNAR="....X.....x.XxXX", BASS=yb("A1"), SYN2=yp("A3", "47"), SYN1=ph(3, "C#6 . B5 . A5 . . E5 . . C#5 . E5 . . .")),
    ], order=[1, 1, 2, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 9, 10, 7, 8, 9, 10, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

# ---------------------------------------------------------------- 11. Funk (Mi dorico)
F_E = ph(9, "E1 . . E2 . E1 G1 . A1 . E2 D2 . B1 D2 .")
F_A = ph(9, "A1 . . A2 . A1 C#2 . E2 . A2 G2 . E2 G2 .")
F_KE = ph("B", ". . . E4/A37 . . E4/A37 . . . . E4/A37 . E4/A37 = .")
F_KA = ph("B", ". . . A3/A4A . . A3/A4A . . . . A3/A4A . A3/A4A = .")
F_D = dict(KICK="X..x..x...x..x..", SNAR="....X..x.x..X..x", HATC="xxXxxxXxxxXxxxXx")
FUNK = dict(name="FUNKBOTL", bpm=106, swing=3, inst=[
    [0, 7, 4, 15, 2, 0, 0, 0], [0, 6, 3, 11, 0, 0, 0, 0], [0, 8, 5, 10, 1, 0, 2, 0], [0, 6, 0, 9, 2, 0, 0, 0],
    [0, 5, 2, 10, 1, 0, 0, 1], [1, 9, 8, 11, 1, 0, 2, 0], [0, 7, 0, 9, 2, 0, 0, 0], [0, 3, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(F_D, BASS=F_E),
    dict(F_D, BASS=F_E, SYN2=F_KE),
    dict(F_D, BASS=F_A, SYN2=F_KA),
    dict(F_D, BASS=F_E, SYN2=F_KE, SYN1=ph(1, "E4 . G4 A4 . A#4 A4 G4 . E4 . D4 E4 . . .")),
    dict(F_D, HATO="..............x.", BASS=F_A, SYN2=F_KA, SYN1=ph(1, "E5 . C#5 . A4 . G4 A4 . . C#5 . E5 G5 . .")),
    dict(F_D, CLAP="....X.......X...", BASS=ph(9, "C1 . C2 . . C1 . G1 A#1 . C2 . G1 . A#1 ."),
         SYN2=ph("B", "C4/A4A . . C4/A4A . . . . C4/A4A . . C4/A4A . . = ."), SYN1=ph(5, "C5 . . C5 . . D5 . E5 . . . G5 . = .")),
    dict(F_D, CLAP="....X.......X...", SNAR="....X..x.x..XxXX", BASS=ph(9, "B1 . B2 . . B1 . F#2 A2 . B2 . F#2 . D#2 ."),
         SYN2=ph("B", "B3/A4A . . B3/A4A . . . . B3/A4A . . B3/A4A . . = ."), SYN1=ph(5, "D#5 . . D#5 . . F#5 . A5 . . . B5 . = .")),
    dict(KICK="X.......X.....x.", CLAP="....X.......X...", PERC="x.xx.xx.x.xx.xx.", BASS=F_E,
         SYN1=ph(5, "E5 . = . . . G5 . A5 . = . . B5 G5 =")),
    ], order=[1, 1, 2, 2, 4, 4, 5, 5, 4, 4, 5, 5, 6, 7, 6, 7, 8, 8, 2, 3, 4, 5, 4, 5, 6, 7])


# ---------------------------------------------------------------- 12. Trance (Mi menor: Em C G D)
def ta(*n):
    """Arpegio en semicorcheas sobre 5 notas del acorde."""
    return ph(1, " ".join(n[k] for k in (0, 1, 2, 3, 1, 2, 3, 4, 2, 3, 4, 3, 2, 1, 0, 1)))


def tb(r):
    return ph(0, " ".join([f". {r} {r} {r}"] * 4))


def tp(n, f):
    return ph("D", f"{n}/A{f} . . . . . . . . . . . . . . .")


T_E, T_C, T_G, T_DD = (ta("E4", "B4", "E5", "G5", "B5"), ta("E4", "G4", "C5", "E5", "G5"), ta("D4", "G4", "B4", "D5", "G5"),
                       ta("D4", "F#4", "A4", "D5", "F#5"))
T_D = dict(KICK="X...X...X...X...", HATO="..X...X...X...X.", HATC="x.x.x.x.x.x.x.x.", CLAP="....X.......X...")
TRANCE = dict(name="SKYLIGHT", bpm=138, swing=0, inst=[
    [0, 6, 4, 15, 1, 0, 0, 0], [0, 6, 2, 9, 1, 0, 0, 0], [0, 10, 9, 10, 1, 0, 3, 1], [0, 6, 0, 9, 2, 0, 0, 0],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 11, 10, 11, 0, 0, 3, 1], [2, 10, 8, 9, 2, 0, 3, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(KICK="X...X...X...X...", SYN1=T_E),
    dict(KICK="X...X...X...X...", HATO="..x...x...x...x.", SYN1=T_C),
    dict(T_D, BASS=tb("E1"), SYN1=T_E, SYN2=tp("E4", "37")),
    dict(T_D, BASS=tb("C1"), SYN1=T_C, SYN2=tp("C4", "47")),
    dict(T_D, BASS=tb("G1"), SYN1=T_G, SYN2=tp("G3", "47")),
    dict(T_D, PERC="..........x..x.x", BASS=tb("D1"), SYN1=T_DD, SYN2=tp("D4", "47")),
    dict(SYN1=ph(6, "B4 . . . G4 . . . E4 . . . F#4 . . ."), SYN2=tp("E4", "37"), BASS=ph(8, "E1 . . . . . . . . . . . . . . .")),
    dict(SYN1=ph(6, "G4 . . . C5 . . . B4 . . . G4 . . ."), SYN2=tp("C4", "47"), BASS=ph(8, "C1 . . . . . . . . . . . . . . .")),
    dict(SNAR="x...x...x...x...", SYN1=T_G, SYN2=tp("G3", "47")),
    dict(SNAR="x.x.x.x.xxxxXXXX", SYN1=T_DD, SYN2=tp("D4", "47")),
    dict(T_D, SMPL="x...............", BASS=tb("E1"), SYN1=ph(5, "B5 . . G5 . . E5 . F#5 . . G5 . . F#5 ."), SYN2=T_E.replace(":1", ":3")),
    dict(T_D, BASS=tb("C1"), SYN1=ph(5, "E5 . . G5 . . C6 . B5 . . G5 . . E5 ."), SYN2=T_C.replace(":1", ":3")),
    dict(T_D, BASS=tb("G1"), SYN1=ph(5, "D5 . . G5 . . B5 . A5 . . G5 . . D5 ."), SYN2=T_G.replace(":1", ":3")),
    dict(T_D, SNAR="............x.XX", BASS=tb("D1"), SYN1=ph(5, "F#5 . . A5 . . D6 . C6 . . A5 . . F#5 ."), SYN2=T_DD.replace(":1", ":3")),
    ], order=[1, 1, 2, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 11, 12, 13, 14, 7, 8, 9, 10, 11, 12, 13, 14])


# ---------------------------------------------------------------- 13. Lo-fi hip hop (Do mayor: Dm7 G7 Cmaj7 Am7)
def lk(n, f):
    return ph("A", f"{n}/A{f} . . . . . . {n}/A{f} . . {n}/A{f} . . . . .")


def lb(r, f):
    return ph(8, f"{r} . . . . . {r} . . . {f} . . . {r} .")


L_D = dict(KICK="X......x..X.....", SNAR="....X.......X...", HATC="x.x.x.xxx.x.x.x.")
LOFI = dict(name="RAINYDAY", bpm=80, swing=6, inst=[
    [0, 9, 6, 15, 2, 0, 0, 0], [0, 8, 2, 9, 2, 0, 1, 0], [2, 11, 8, 9, 2, 0, 3, 0], [0, 9, 3, 9, 1, 0, 1, 0],
    [0, 4, 0, 8, 1, 0, 0, 0], [1, 10, 8, 9, 1, 0, 3, 0], [3, 11, 8, 8, 1, 0, 2, 0], [0, 2, 0, 8, 0, 0, 0, 0]],
    patterns=[
    dict(SYN2=lk("D4", "3A"), PERC="....x.......x..."),
    dict(SYN2=lk("G3", "4A"), PERC="....x.......x..."),
    dict(L_D, BASS=lb("D1", "A1"), SYN2=lk("D4", "3A")),
    dict(L_D, BASS=lb("G1", "D1"), SYN2=lk("G3", "4A")),
    dict(L_D, BASS=lb("C1", "G1"), SYN2=lk("C4", "4B")),
    dict(L_D, KICK="X......x..X..x..", BASS=lb("A1", "E1"), SYN2=lk("A3", "3A")),
    dict(L_D, BASS=lb("D1", "A1"), SYN2=lk("D4", "3A"), SYN1=ph("E", "F5 . . E5 . . D5 . . . A4 . C5 . . .")),
    dict(L_D, BASS=lb("G1", "D1"), SYN2=lk("G3", "4A"), SYN1=ph("E", "D5 . . B4 . . G4 . . . B4 . D5 . . .")),
    dict(L_D, BASS=lb("C1", "G1"), SYN2=lk("C4", "4B"), SYN1=ph("E", "E5 . . D5 . . B4 . . . G4 . B4 . . .")),
    dict(L_D, HATO="..............x.", BASS=lb("A1", "E1"), SYN2=lk("A3", "3A"), SYN1=ph("E", "C5 . . B4 . . A4 . . . E4 . G4 . . .")),
    dict(L_D, BASS=lb("D1", "A1"), SYN2=lk("D4", "3A"), SYN1=ph("C", ". . A5 . F5 . . . . . D5 . . . E5 .")),
    dict(L_D, BASS=lb("G1", "D1"), SYN2=lk("G3", "4A"), SYN1=ph("C", ". . F5 . D5 . . . . . B4 . . . D5 .")),
    ], order=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 7, 8, 9, 10, 11, 12, 5, 6, 7, 8, 9, 10, 11, 12])


# ---------------------------------------------------------------- 14. Tango electronico (Re menor)
def gb(r, f):
    """Marcato: cuatro negras."""
    return ph(9, f"{r} . . . {f} . . . {r} . . . {f} . {r} .")


def gk(n, f):
    """Sincopa 3-3-2."""
    return ph(2, f"{n}/A{f} . . {n}/A{f} . . {n}/A{f} . {n}/A{f} . . {n}/A{f} . . {n}/A{f} .")


G_D = dict(KICK="X...X...X...X...", HATC="..x...x...x...x.", CLAP="............x..x")
G_C = dict(G_D, HATO="..x...x...x...x.", HATC="x.xxx.xxx.xxx.xx", SNAR="....X.......X..x", PERC="x..x..x.x..x..x.")
TANGO = dict(name="TANGOBOT", bpm=120, swing=0, inst=[
    [0, 8, 5, 15, 2, 0, 0, 0], [1, 12, 11, 12, 1, 0, 5, 0], [0, 6, 2, 8, 0, 0, 0, 1], [0, 7, 2, 11, 2, 0, 0, 0],
    [0, 4, 0, 9, 0, 0, 0, 0], [1, 10, 9, 10, 2, 0, 4, 0], [0, 7, 0, 9, 2, 0, 0, 0], [0, 2, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(HATC="..x...x...x...x.", BASS=gb("D1", "A1"), SYN2=gk("D4", "37")),
    dict(HATC="..x...x...x...x.", SNAR="............x.xX", BASS=gb("A1", "E1"), SYN2=gk("A3", "4A")),
    dict(G_D, BASS=gb("D1", "A1"), SYN2=gk("D4", "37"), SYN1=ph(1, "A5 . . G#5 A5 . F5 . D5 . . E5 F5 . D5 .")),
    dict(G_D, BASS=gb("G1", "D1"), SYN2=gk("G3", "37"), SYN1=ph(1, "A#5 . . A5 A#5 . G5 . D5 . . E5 F5 . G5 .")),
    dict(G_D, BASS=gb("A1", "E1"), SYN2=gk("A3", "4A"), SYN1=ph(1, "G5 . . F5 E5 . C#5 . A4 . . A#4 A4 . C#5 .")),
    dict(G_D, TOM="..........x.xxXX", BASS=gb("D1", "A1"), SYN2=gk("D4", "37"), SYN1=ph(1, "D5 . . C#5 D5 . F5 . A5/V44 . . . . . = .")),
    dict(G_C, BASS=gb("F1", "C1"), SYN2=gk("F3", "47"), SYN1=ph(3, "C6 . . A5 . . F5 . A5 . . C6 . . F5 .")),
    dict(G_C, BASS=gb("C1", "G1"), SYN2=gk("C4", "4A"), SYN1=ph(3, "C6 . . G5 . . E5 . G5 . . A#5 . . G5 .")),
    dict(G_C, BASS=gb("A1", "E1"), SYN2=gk("A3", "4A"), SYN1=ph(3, "C#6 . . A5 . . G5 . E5 . . G5 . . E5 .")),
    dict(G_C, BASS=gb("D1", "A1"), SYN2=gk("D4", "37"), SYN1=ph(3, "F5 . E5 . D5 . . . A4 . C#5 . D5 . = .")),
    ], order=[1, 1, 1, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 9, 10, 7, 8, 9, 10, 3, 4, 5, 6, 7, 8, 9, 10])

# ---------------------------------------------------------------- 15. Candombe (La menor)
# Chico en CONH (calla en cada tiempo), piano en TOM, repique en CONL y la madera en PERC
def nb(r, f):
    return ph(9, f"{r} . . {r} . . {f} . {r} . . . {f} . . .")


def nk(n, f):
    return ph("B", f". . {n}/A{f} . . {n}/A{f} . . . . {n}/A{f} . . {n}/A{f} . .")


N_D = dict(PERC="X..X..X...X.X...", CONH=".xxX.xxX.xxX.xxX")
N_P = dict(N_D, TOM="X.....x.X...x...", CONL="..x.x.....x.x..x")
N_R = dict(N_D, TOM="X..x..x.X.x.x.x.", CONL="x.xXx.xXx.xXx.xX", SHAK="x...x...x...x...")
CANDOMBE = dict(name="CANDOMBE", bpm=112, swing=2, drums=dict(PERC="WOODBLOCK", TOM="TOM FLOOR", CONH="CONGA SLAP", CONL="CONGA HIGH", SMPL=("GLASS", "TIMBALE", 8)), inst=[
    [0, 7, 4, 15, 2, 0, 0, 0], [0, 9, 6, 11, 1, 0, 3, 0], [0, 6, 2, 9, 2, 0, 0, 0], [0, 8, 5, 10, 0, 0, 3, 1],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 10, 9, 10, 2, 0, 4, 0], [2, 10, 8, 9, 1, 0, 3, 0], [0, 3, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(PERC="X..X..X...X.X..."),
    dict(N_D),
    dict(N_P),
    dict(N_P, BASS=nb("A1", "E1"), SYN2=nk("A3", "37")),
    dict(N_P, BASS=nb("D1", "A1"), SYN2=nk("D4", "37")),
    dict(N_P, BASS=nb("E1", "B1"), SYN2=nk("E3", "4A")),
    dict(N_P, BASS=nb("A1", "E1"), SYN2=nk("A3", "37"), SYN1=ph(1, "E5 . . E5 . D5 C5 . D5 . . C5 . . A4 .")),
    dict(N_P, BASS=nb("D1", "A1"), SYN2=nk("D4", "37"), SYN1=ph(1, "F5 . . F5 . E5 D5 . E5 . . D5 . . A4 .")),
    dict(N_P, BASS=nb("E1", "B1"), SYN2=nk("E3", "4A"), SYN1=ph(1, "E5 . . D5 . B4 G#4 . B4 . . D5 . . B4 .")),
    dict(N_P, CONL="..x.x.....x.xXXX", BASS=nb("A1", "E1"), SYN2=nk("A3", "37"), SYN1=ph(1, "C5 . . B4 . . A4/V34 . . . . . = . . .")),
    dict(N_R, SMPL="x...............", CRSH="X...............", BASS=nb("F1", "C1"), SYN2=nk("F3", "47"), SYN1=ph(5, "A5 . . G5 . F5 . . C5 . . F5 . . A5 .")),
    dict(N_R, BASS=nb("G1", "D1"), SYN2=nk("G3", "47"), SYN1=ph(5, "B5 . . A5 . G5 . . D5 . . G5 . . B5 .")),
    dict(N_R, SMPL="..X..X..X.X.XXXX"),
    ], order=[1, 2, 3, 3, 4, 5, 6, 4, 7, 8, 9, 10, 7, 8, 9, 10, 11, 12, 11, 12, 13, 13, 7, 8, 9, 10, 11, 12, 11, 12, 3, 13])


# ---------------------------------------------------------------- 16. Salsa (Re menor: Dm Gm A7)
# Clave 3-2, tumbao de congas, campana, cascara en RIDE y bajo anticipado
def vb(r, f, n):
    """El ultimo golpe ya es la raiz del acorde que viene."""
    return ph(8, f". . . . . . {f} . . . . . {n} . . .") if r is None else ph(8, f"{r} . . . . . {f} . . . . . {n} . . .")


def vm(a, b, c, d):
    """Montuno: octavas y acorde partido."""
    return ph(2, f"{a} . {b} {c} . {b} . {d} . {b} {c} . {b} . {d} .")


V_D = dict(CLAV="X..X..X...X.X...", CONH="..x...X...x...X.", CONL="......xx......xx", SHAK="x.x.x.x.x.x.x.x.")
V_C = dict(KICK="X.......X.......", CLAV="X..X..X...X.X...", COWB="X...x.x.X...x.x.", CONL="......xx......xx", CONH="..x.......x.....", RIDE="x...x.x.x...x.x.")
V_1, V_2, V_3 = vm("D5", "F4", "A4", "D4"), vm("D5", "G4", "A#4", "D4"), vm("C#5", "G4", "A4", "E4")
SALSA = dict(name="SALSABOT", bpm=96, swing=0, drums=dict(CONH="CONGA SLAP", COWB="AGOGO", SMPL=("TIMBALE", "VOICE HEY", 8)), inst=[
    [0, 7, 4, 15, 2, 0, 0, 0], [0, 9, 7, 11, 2, 0, 3, 0], [0, 5, 3, 9, 1, 0, 0, 0], [0, 10, 8, 11, 1, 0, 2, 0],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 10, 9, 10, 0, 0, 4, 1], [0, 7, 0, 9, 2, 0, 0, 0], [0, 3, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(CLAV="X..X..X...X.X...", SYN2=V_1),
    dict(V_D, SYN2=V_1),
    dict(V_D, BASS=vb("D1", "A1", "G1"), SYN2=V_1),
    dict(V_D, BASS=vb(None, "D1", "A1"), SYN2=V_2),
    dict(V_D, BASS=vb(None, "E1", "A1"), SYN2=V_3),
    dict(V_D, BASS=vb(None, "E1", "D1"), SYN2=V_3, SMPL="..........x.xxxx"),
    dict(V_D, BASS=vb("D1", "A1", "G1"), SYN2=V_1, SYN1=ph(1, "A4 . D5 . F5 . . E5 . . D5 . . . A4 .")),
    dict(V_D, BASS=vb(None, "D1", "A1"), SYN2=V_2, SYN1=ph(1, "A#4 . D5 . G5 . . F5 . . D5 . . . A#4 .")),
    dict(V_D, BASS=vb(None, "E1", "A1"), SYN2=V_3, SYN1=ph(1, "C#5 . E5 . G5 . . F5 . . E5 . . . C#5 .")),
    dict(V_D, BASS=vb(None, "E1", "D1"), SYN2=V_3, SYN1=ph(1, "E5 . . D5 . C#5 . . D5/V34 . . . . . = ."), SMPL="............xxxx"),
    dict(V_C, CRSH="X...............", SMPL="X...............", BASS=vb("D1", "A1", "G1"), SYN2=V_1, SYN1=ph(3, "D5 . . F5 . . A5 . . . A5 . G5 . F5 .")),
    dict(V_C, BASS=vb(None, "D1", "A1"), SYN2=V_2, SYN1=ph(3, "G5 . . A#5 . . D6 . . . A#5 . A5 . G5 .")),
    dict(V_C, BASS=vb(None, "E1", "A1"), SYN2=V_3, SYN1=ph(3, "A5 . . G5 . . E5 . . . C#5 . E5 . G5 .")),
    dict(V_C, BASS=vb(None, "E1", "D1"), SYN2=V_3, SYN1=ph(3, "F5 . . E5 . . D5 . . . . . = . . ."), SMPL="........x.x.xxxx"),
    dict(CONH="..x...X...x..xX.", CONL="x...x.xxx...x.xx", CLAV="X..X..X...X.X...", COWB="....x.......x..."),
    ], order=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 7, 8, 9, 10, 11, 12, 13, 14, 11, 12, 13, 14, 15, 15, 7, 8, 9, 10, 11, 12, 13, 14])


# ---------------------------------------------------------------- 17. Hip hop de la vieja escuela (Do menor), con golpe de orquesta y voz
def ob(a, b):
    return ph(9, f"{a} . . {a} . . {b} . {a} . {b} . . {a} . .")


O_D = dict(KICK="X..x...x..X.....", SNAR="....X.......X...", HATC="x.x.x.x.x.x.x.x.", COWB="..x..x....x..x..")
O_C = dict(O_D, HATC="xxxxxxxxxxxxxxxx", CLAP="....X.......X...", RIDE="x...x...x...x...")
HEYBOTTLE = dict(name="HEYBOTTL", bpm=104, swing=3, drums=dict(KICK="KICK HARD", SNAR="SNARE GATED", SMPL=("ORCH HIT", "VOICE HEY", 8)), inst=[
    [0, 7, 4, 15, 2, 0, 0, 0], [0, 8, 5, 11, 2, 0, 2, 0], [0, 6, 2, 9, 1, 0, 0, 0], [0, 10, 8, 10, 0, 0, 3, 1],
    [0, 4, 0, 9, 0, 0, 0, 0], [0, 9, 7, 10, 1, 4, 2, 0], [0, 7, 0, 9, 2, 0, 0, 0], [0, 3, 0, 9, 0, 0, 0, 0]],
    patterns=[
    dict(SMPL="x...............", CRSH="X..............."),
    dict(O_D, SMPL="x..............."),
    dict(O_D, BASS=ob("C1", "A#1"), SMPL="x..............."),
    dict(O_D, BASS=ob("C1", "D#1"), SMPL="..............X."),
    dict(O_D, BASS=ob("C1", "A#1"), SMPL="x...............", SYN1=ph(1, "C5 . D#5 . . F5 . D#5 . . C5 . A#4 . C5 .")),
    dict(O_D, BASS=ob("C1", "D#1"), SMPL="..............X.", SYN1=ph(1, "C5 . D#5 . . F5 . G5 . . F5 . D#5 . . .")),
    dict(O_C, BASS=ob("G#1", "D#1"), SYN2=ph("B", ". . G#3/A47 . . . G#3/A47 . . . G#3/A47 . . . G#3/A47 ."), SYN1=ph(3, "D#5 . . C5 . . G#4 . . . C5 . D#5 . . .")),
    dict(O_C, BASS=ob("A#1", "F1"), SMPL="..............X.", SYN2=ph("B", ". . A#3/A47 . . . A#3/A47 . . . A#3/A47 . . . A#3/A47 ."), SYN1=ph(3, "F5 . . D5 . . A#4 . . . D5 . F5 . . .")),
    dict(SMPL="x.....x...x.....", CLAP="....X.......X...", COWB="x.xx.xx.x.xx.xx."),
    dict(SMPL="X...X...X.X.XXXX", TOM="..x...x..x.x....", HATC="x.x.x.x.x.x.x.x."),
    dict(O_C, CRSH="X...............", BASS=ob("C1", "A#1"), SMPL="x.........x.....", SYN2=ph(2, "C4 G4 D#4 G4 C4 G4 D#4 G4 C4 G4 D#4 G4 A#3 G4 D#4 G4"), SYN1=ph(5, "G5 . . G5 . F5 . D#5 . . F5 . D#5 . C5 .")),
    ], order=[1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 7, 8, 7, 8, 9, 10, 11, 6, 11, 6, 7, 8, 7, 8, 9, 10, 11, 6, 3, 4])

SONGS = [TECHNO, DNB, CHIP, ELECTRO, ACID, HOUSE, CUMBIA, BOSS, REGGAETON, SYNTHPOP, FUNK, TRANCE, LOFI, TANGO,
         CANDOMBE, SALSA, HEYBOTTLE]
TITLES = ["TECHNO            130 BPM", "DRUM N BASS       174 BPM", "BOTTLE QUEST      150 BPM",
          "MIDNIGHT GLASS    112 BPM", "ACID BOTTLE       138 BPM", "GLASS HOUSE       124 BPM",
          "CUMBIA 8 BIT       98 BPM", "BOSS BREAKER      168 BPM", "REGGAETON          94 BPM",
          "NEON SYNTHPOP     118 BPM", "BOTTLE FUNK       106 BPM", "SKYLIGHT TRANCE   138 BPM",
          "RAINY LO-FI        80 BPM", "ELECTRO TANGO     120 BPM", "CANDOMBE          112 BPM",
          "SALSA BOTTLE       96 BPM", "HEY BOTTLE        104 BPM", "NEW EMPTY SONG"]
