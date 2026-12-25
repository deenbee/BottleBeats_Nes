"""Las 8 canciones demo del ROM.

Baterias: 'x' = paso, 'X' = paso con acento.
Melodia: 16 celdas separadas por espacios:
    .            vacio          =            nota OFF
    C3:1         nota:instrumento             C3:1/A37   con efecto (letra + 2 hex)
Instrumento: ATTACK DECAY SUST VOLUME DUTY SWEEP VIBRATO DETUNE
"""
LANES = ["KICK", "SNAR", "HATC", "HATO", "CLAP", "TOM", "PERC", "SMPL"]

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

SONGS = [TECHNO, DNB, CHIP, ELECTRO, ACID, HOUSE, CUMBIA, BOSS]
TITLES = ["TECHNO            130 BPM", "DRUM N BASS       174 BPM", "BOTTLE QUEST      150 BPM",
          "MIDNIGHT GLASS    112 BPM", "ACID BOTTLE       138 BPM", "GLASS HOUSE       124 BPM",
          "CUMBIA 8 BIT       98 BPM", "BOSS BREAKER      168 BPM", "NEW EMPTY SONG"]
