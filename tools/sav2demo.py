"""Pasa una cancion hecha en la ROM a una demo propia, en la carpeta demos/.

Lee el .sav de Mesen, que se escribe al cerrarlo, o un estado guardado (.mss), que se puede hacer en cualquier momento.

    python tools/sav2demo.py                                 busca partidas guardadas y las describe
    python tools/sav2demo.py cancion.mss                     describe la cancion, sin escribir nada
    python tools/sav2demo.py cancion.mss "MI CANCION"        la agrega a demos/
    python tools/build.py                                    arma la ROM con todas

El archivo solo se lee. La demo guarda instrumentos, sonidos de bateria, patrones, orden, tempo, swing y volumenes.
"""
import glob
import json
import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEMOS = os.path.join(ROOT, "demos")
sys.path.insert(0, HERE)
import drums
import songs

# lugares dentro de la RAM del cartucho (main.asm)
MAGIC, INST, PLEN, MIX, ORDER, PATS, IMAG, INST16 = 0, 0x10, 0x50, 0x70, 0x80, 0x200, 0x1910, 0x1920
MIX2, XMAG, PATS2 = 0x19A0, 0x19A8, 0x1A00         # segunda pagina de bateria
DRUM, DMAG = 0x1E20, 0x1EA0                         # sonidos de bateria
PATSIZE = 176
MAXNAME = 17


def factory():
    """Instrumentos 8 a F de fabrica, los que pone la ROM al cargar una demo."""
    return [bytes(i) for i in songs.INST2]


def patname(p):
    return "ABCD"[p >> 3] + str((p & 7) + 1)


def cartram(d):
    """RAM del cartucho: el .sav tal cual, o la que lleva adentro un estado de Mesen."""
    if d[:3] != b"MSS":
        return d
    key = b"mapper.saveRam\0"
    for m in re.finditer(rb"\x78[\x01\x5e\x9c\xda]", d):                  # una imagen y los datos, comprimidos aparte
        try:
            x = zlib.decompressobj().decompress(d[m.start():])
        except zlib.error:
            continue
        i = x.find(key)
        if i >= 0:
            i += len(key)
            return x[i + 4:i + 4 + int.from_bytes(x[i:i + 4], "little")]
    raise ValueError("no pude leer ese estado de Mesen")


def convert(d):
    """Contenido del archivo -> (256 bytes de cabecera, patrones, agregados: segunda pagina de bateria y sonidos, avisos). ValueError si no sirve."""
    d = cartram(d)
    if len(d) < 0x19A0 or d[:4] != b"BBN1":
        raise ValueError("no tiene una cancion de Bottle Beats NES")
    d = d.ljust(0x2000, b"\xff")
    bpm, swing, length = d[4], d[5], d[6]
    order = list(d[ORDER:ORDER + length])
    if not 40 <= bpm <= 250 or not 1 <= length <= 128 or max(order) > 31:
        raise ValueError("la cancion esta danada")
    notes = []
    used = sorted(set(order))
    pats = {p: bytearray(d[PATS + p * PATSIZE:PATS + (p + 1) * PATSIZE]) for p in range(32)}
    more = {p: d[PATS2 + p * 32:PATS2 + p * 32 + 32] if d[XMAG:XMAG + 2] == b"P2" else bytes(32) for p in pats}
    if not any(any(more[p][:16]) or any(pats[p][:16] + pats[p][32:48] + pats[p][80:96] + pats[p][128:144]) for p in used):
        raise ValueError("la cancion esta vacia")
    out = [patname(p) for p in pats if p not in used and any(pats[p] + more[p])]
    if out:
        notes.append("quedan afuera los patrones que no estan en SONG: " + " ".join(out))

    # 16 instrumentos; las canciones anteriores a la 1.4 solo tienen los de la cabecera
    fab = factory()
    if d[IMAG:IMAG + 2] == b"16":
        inst = [bytes(d[INST16 + i * 8:INST16 + i * 8 + 8]) for i in range(16)]
    else:
        inst = [bytes(d[INST + i * 8:INST + i * 8 + 8]) for i in range(8)] + fab
    cells = [(p, t + s) for p in used for t in (32, 80, 128) for s in range(16) if pats[p][t + s] >= 2]
    uses = {pats[p][c + 16] & 15 for p, c in cells}
    # una demo solo trae los instrumentos 0 a 7: los 8 a F cambiados pasan a un lugar libre
    free = [i for i in range(8) if i not in uses]
    moved = [i for i in sorted(uses) if i > 7 and inst[i] != fab[i - 8]]
    if len(moved) > len(free):
        raise ValueError(f"usa {len(uses)} instrumentos y {len(moved)} de los 8 a F estan cambiados: en una demo entran 8 propios")
    where = dict(zip(moved, free))
    for a, b in where.items():
        inst[b] = inst[a]
        notes.append(f"el instrumento {a:X} pasa a ser el {b}")
    for p, c in cells:
        i = pats[p][c + 16]
        pats[p][c + 16] = i & 0xF0 | where.get(i & 15, i & 15)

    new = {p: i for i, p in enumerate(used)}                               # sin huecos, en el mismo orden
    plen = [d[PLEN + p] for p in used]
    if any(not 1 <= v <= 16 for v in plen):
        raise ValueError("la cancion esta danada (pasos por patron)")
    extra = b""
    if any(any(more[p][:16]) for p in used):
        extra = b"".join(bytes(more[p]) for p in used) + bytes(min(15, v) for v in d[MIX2:MIX2 + 8])
    flags = int(len(extra) > 0)
    kit = bytes(d[DRUM:DRUM + 128])
    if d[DMAG:DMAG + 2] == b"D1" and kit != bytes(drums.kit()):
        if any(v > (31 if i % 8 == 0 else 15) for i, v in enumerate(kit)) or max(kit[57:59]) >= len(drums.SAMPLES):
            raise ValueError("la cancion esta danada (sonidos de bateria)")
        extra, flags = extra + kit, flags | 2
    head = bytes(d[:7]) + bytes([flags]) + bytes(d[8:16]) + b"".join(inst[:8]) + bytes(plen + [16] * (32 - len(used)))
    head += bytes(min(15, v) for v in d[MIX:MIX + 11]) + bytes(5) + bytes(new[p] for p in order) + bytes(128 - length)
    assert len(head) == 256
    return head, [bytes(pats[p]) for p in used], extra, notes


def title(name, bpm):
    return f"{name:<{MAXNAME}}{bpm:>4} BPM"


def load():
    """Las demos propias, por nombre de archivo: lista de (titulo, bytes, cantidad de patrones)."""
    out = []
    for f in sorted(glob.glob(os.path.join(DEMOS, "*.json"))):
        j = json.load(open(f, encoding="utf-8"))
        head, pats = bytes.fromhex("".join(j["cabecera"])), [bytes.fromhex(p) for p in j["patrones"]]
        assert len(head) == 256 and head[:4] == b"BBN1" and 1 <= len(pats) <= 32 and all(len(p) == PATSIZE for p in pats), f
        assert max(head[ORDER:ORDER + head[6]]) < len(pats) and valid(j["titulo"]), f
        extra = bytes.fromhex(j.get("bateria2", ""))
        assert len(extra) == (len(pats) * 32 + 8 if head[7] & 1 else 0) + (128 if head[7] & 2 else 0), f
        out.append((title(j["titulo"], head[4]), head + b"".join(pats) + extra, len(pats)))
    return out


def valid(name):
    return re.fullmatch(r"[A-Z0-9 !#&'()*+,./:;=?-]{1,%d}" % MAXNAME, name) is not None


def describe(path):
    d = open(path, "rb").read()
    head, pats, extra, notes = convert(d)
    print(f"{path}\n  {head[4]} BPM, swing {head[5]}, {head[6]} posiciones, {len(pats)} patrones, {256 + len(pats) * PATSIZE + len(extra)} bytes en la ROM")
    for n in notes:
        print("  aviso:", n)
    return head, pats, extra


def find():
    home = os.path.expanduser("~")
    dirs = [os.path.join(home, *d, m) for d in (("Documents",), ("OneDrive", "Documents")) for m in ("MesenCE", "Mesen2")] + [ROOT]
    files = [f for p in dirs for q in ("Saves/*.sav", "SaveStates/*.mss") for f in glob.glob(os.path.join(p, q))]
    return sorted(files, key=os.path.getmtime, reverse=True)


def main(a):
    if not a:
        n = 0
        for f in find():
            try:
                describe(f)
                n += 1
            except ValueError as e:
                if "no tiene" not in str(e) and "no pude" not in str(e):
                    print(f"{f}\n  {e}")
        if not n:
            print("No encontre canciones. Pasa la ruta del archivo: .sav (carpeta Saves de Mesen) o .mss (SaveStates).")
        return 0
    try:
        head, pats, extra = describe(a[0])
    except (ValueError, OSError) as e:
        print("No se pudo:", e)
        return 1
    if len(a) < 2:
        return 0
    name = " ".join(a[1:]).upper().strip()
    if not valid(name):
        print(f"El titulo admite hasta {MAXNAME} letras sin acento, numeros y signos comunes.")
        return 1
    os.makedirs(DEMOS, exist_ok=True)
    nums = [int(m.group()) for f in os.listdir(DEMOS) if (m := re.match(r"\d+", f))]
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "demo"
    out = os.path.join(DEMOS, f"{max(nums, default=0) + 1:02d}_{slug}.json")
    h = head.hex()
    more = dict(bateria2=extra.hex()) if extra else {}
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(titulo=name, cabecera=[h[i:i + 64] for i in range(0, 512, 64)], patrones=[p.hex() for p in pats], **more), f, indent=1)
    print("Agregada:", out, "\nAhora: python tools/build.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
