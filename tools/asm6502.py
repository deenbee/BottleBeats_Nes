"""Ensamblador 6502 minimo (sintaxis parecida a ca65), sin dependencias.

Bancos de 16 KB: .bank 0-6 ocupan $8000 y .bank 7 queda fijo en $C000. Usar desde un banco una etiqueta de
otro que no sea el fijo es un error, salvo que se escriba con ! adelante (jsr !u_seq): el banco ya esta puesto.

Soporta: etiquetas, @locales, NOMBRE = expr, .zeropage/.bss/.sram/.code,
.res, .byte, .word, .align, .org, .include, y saltos largos jeq/jne/jcc/jcs/jmi/jpl.
"""
import os
import re

M = {}  # (mnemonico, modo) -> opcode


def _ops(name, **modes):
    for m, o in modes.items():
        M[(name, m)] = o


for n, base in dict(ora=0x00, **{"and": 0x20}, eor=0x40, adc=0x60, lda=0xA0, cmp=0xC0, sbc=0xE0).items():
    _ops(n, imm=base + 9, zp=base + 5, zpx=base + 0x15, abs=base + 0xD, absx=base + 0x1D,
         absy=base + 0x19, indx=base + 1, indy=base + 0x11)
_ops("sta", zp=0x85, zpx=0x95, abs=0x8D, absx=0x9D, absy=0x99, indx=0x81, indy=0x91)
_ops("stx", zp=0x86, zpy=0x96, abs=0x8E)
_ops("sty", zp=0x84, zpx=0x94, abs=0x8C)
_ops("ldx", imm=0xA2, zp=0xA6, zpy=0xB6, abs=0xAE, absy=0xBE)
_ops("ldy", imm=0xA0, zp=0xA4, zpx=0xB4, abs=0xAC, absx=0xBC)
_ops("cpx", imm=0xE0, zp=0xE4, abs=0xEC)
_ops("cpy", imm=0xC0, zp=0xC4, abs=0xCC)
_ops("bit", zp=0x24, abs=0x2C)
_ops("inc", zp=0xE6, zpx=0xF6, abs=0xEE, absx=0xFE)
_ops("dec", zp=0xC6, zpx=0xD6, abs=0xCE, absx=0xDE)
for n, b in dict(asl=0x00, rol=0x20, lsr=0x40, ror=0x60).items():
    _ops(n, acc=b + 0xA, zp=b + 6, zpx=b + 0x16, abs=b + 0xE, absx=b + 0x1E)
_ops("jmp", abs=0x4C, ind=0x6C)
_ops("jsr", abs=0x20)
for n, o in dict(brk=0, php=8, clc=0x18, plp=0x28, sec=0x38, rti=0x40, pha=0x48, cli=0x58, rts=0x60, pla=0x68,
                 sei=0x78, dey=0x88, txa=0x8A, tya=0x98, txs=0x9A, tay=0xA8, tax=0xAA, clv=0xB8, tsx=0xBA,
                 iny=0xC8, dex=0xCA, cld=0xD8, inx=0xE8, nop=0xEA, sed=0xF8).items():
    _ops(n, imp=o)
BR = dict(bpl=0x10, bmi=0x30, bvc=0x50, bvs=0x70, bcc=0x90, bcs=0xB0, bne=0xD0, beq=0xF0)
LONG = {"j" + k[1:]: v ^ 0x20 for k, v in BR.items()}
MNEM = {k[0] for k in M}
LAST = 7                                        # banco fijo


class AsmError(Exception):
    pass


def _split(s):
    """Separa por comas fuera de comillas."""
    out, cur, q = [], "", None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
        elif c in "\"'":
            q = c
            cur += c
        elif c == ",":
            out.append(cur.strip())
            cur = ""
        else:
            cur += c
    if cur.strip():
        out.append(cur.strip())
    return out


def _strip(line):
    q = None
    for i, c in enumerate(line):
        if q:
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == ";":
            return line[:i]
    return line


class Assembler:
    def __init__(self):
        self.lines = []
        self.sym = {}
        self.zpchoice = {}
        self.symbank = {}

    def load(self, path):
        for n, l in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            l = _strip(l).rstrip()
            m = re.match(r'\s*\.include\s+"(.+)"', l)
            if m:
                self.load(os.path.join(os.path.dirname(path), m.group(1)))
            elif l.strip():
                self.lines.append((f"{os.path.basename(path)}:{n}", l.strip()))

    def ev(self, e, strict):
        e = e.strip()
        if e[:1] in "<>":
            v = self.ev(e[1:], strict)
            return None if v is None else (v & 255 if e[0] == "<" else (v >> 8) & 255)
        e = re.sub(r"'(.)'", lambda m: str(ord(m.group(1))), e)
        e = re.sub(r"\$([0-9A-Fa-f]+)", r"0x\1", e)
        e = re.sub(r"%([01]+)", r"0b\1", e)
        e = re.sub(r"@(\w+)", lambda m: f"{self.scope}__{m.group(1)}", e)
        try:
            return int(eval(e.replace("/", "//"), {"__builtins__": {}}, self.sym))
        except NameError as x:
            if strict:
                raise AsmError(str(x))
            return None

    def emit(self, *bs):
        if self.seg == "code" and self.final:
            for i, b in enumerate(bs):
                a = self.pc["code"] + i
                if a >> 14 != (3 if self.bank == LAST else 2):
                    raise AsmError(f"el banco {self.bank} se paso de tamano")
                a = self.bank * 0x4000 + (a & 0x3FFF)
                if self.used[a]:
                    raise AsmError(f"solape en ${a:05X}")
                self.out[a] = b & 255
                self.used[a] = 1
        self.pc[self.seg] += len(bs)

    def run(self, final):
        self.final = final
        self.pc = dict(zeropage=0x00, bss=0x0340, sram=0x6000, code=0x8000)
        self.bank, self.pcs = 0, [0x8000] * LAST + [0xC000]
        self.seg, self.scope = "code", ""
        self.out, self.used = bytearray(b"\xFF" * 0x20000), bytearray(0x20000)
        for i, (where, l) in enumerate(self.lines):
            try:
                self.line(i, l)
            except AsmError as x:
                raise SystemExit(f"{where}: {x}\n    {l}")
            except Exception as x:
                raise SystemExit(f"{where}: {type(x).__name__} {x}\n    {l}")

    def define(self, name, v, label=False):
        if self.final and self.sym.get(name) != v:
            raise AsmError(f"fase: {name} {self.sym.get(name)} -> {v}")
        if not self.final and name in self.sym:
            raise AsmError(f"duplicado: {name}")
        self.sym[name] = v
        if label and self.seg == "code" and self.bank != LAST:
            self.symbank[name] = self.bank

    def line(self, i, l):
        m = re.match(r"(@?\w+)\s*:(.*)", l)
        if m:
            n = m.group(1)
            if n[0] == "@":
                n = f"{self.scope}__{n[1:]}"
            else:
                self.scope = n
            self.define(n, self.pc[self.seg], True)
            l = m.group(2).strip()
            if not l:
                return
        m = re.match(r"(\w+)\s*=\s*(.+)", l)
        if m:
            return self.define(m.group(1), self.ev(m.group(2), True))
        p = l.split(None, 1)
        op, arg = p[0].lower(), (p[1].strip() if len(p) > 1 else "")
        if op in (".zeropage", ".bss", ".sram", ".code"):
            self.seg = op[1:]
        elif op == ".bank":
            self.pcs[self.bank] = self.pc["code"]
            self.bank, self.seg = self.ev(arg, True), "code"
            self.pc["code"] = self.pcs[self.bank]
        elif op == ".res":
            n = self.ev(arg, True)
            self.emit(*([0] * n)) if self.seg == "code" else self.pc.__setitem__(self.seg, self.pc[self.seg] + n)
        elif op == ".org":
            v = self.ev(arg, True)
            if v < self.pc[self.seg]:
                raise AsmError(f".org hacia atras (${self.pc[self.seg]:04X})")
            self.pc[self.seg] = v
        elif op == ".align":
            n = self.ev(arg, True)
            self.pc[self.seg] = (self.pc[self.seg] + n - 1) // n * n
        elif op == ".byte":
            for a in _split(arg):
                if a[0] == '"':
                    self.emit(*a[1:-1].encode("ascii"))
                else:
                    self.emit(self.ev(a, self.final) or 0)
        elif op == ".word":
            for a in _split(arg):
                v = self.ev(a, self.final) or 0
                self.emit(v, v >> 8)
        elif op in BR or op in LONG:
            arg = self.near(arg)
            t = self.ev(arg, self.final)
            if op in LONG:
                self.emit(LONG[op], 3, 0x4C, (t or 0), (t or 0) >> 8)
            else:
                d = 0 if t is None else t - (self.pc["code"] + 2)
                if self.final and not -128 <= d <= 127:
                    raise AsmError(f"salto fuera de rango ({d})")
                self.emit(BR[op], d)
        elif op in MNEM:
            self.instr(i, op, arg)
        else:
            raise AsmError(f"no entiendo '{op}'")

    def near(self, a):
        if "!" in a:
            return a.replace("!", "")
        for n in re.findall(r"(?<![@$\w])[A-Za-z_]\w*", a) if self.final else ():
            if self.symbank.get(n, self.bank) != self.bank:
                raise AsmError(f"{n} esta en el banco {self.symbank[n]} y esto en el {self.bank}")
        return a

    def instr(self, i, op, a):
        if not a:
            return self.emit(M[(op, "imp" if (op, "imp") in M else "acc")])
        if a.lower() == "a" and (op, "acc") in M:
            return self.emit(M[(op, "acc")])
        a = self.near(a)
        if a[0] == "#":
            v = self.ev(a[1:], self.final) or 0
            if not -128 <= v <= 255:
                raise AsmError(f"inmediato fuera de rango {v}")
            return self.emit(M[(op, "imm")], v)
        for rx, mode in ((r"\((.+),\s*[xX]\)$", "indx"), (r"\((.+)\),\s*[yY]$", "indy"), (r"\((.+)\)$", "ind"),
                         (r"(.+),\s*([xX])$", "x"), (r"(.+),\s*([yY])$", "y"), (r"(.+)$", "")):
            m = re.match(rx, a)
            if m:
                break
        v = self.ev(m.group(1), self.final)
        if mode in ("indx", "indy"):
            return self.emit(M[(op, mode)], v or 0)
        if mode == "ind":
            return self.emit(M[(op, mode)], v or 0, (v or 0) >> 8)
        if not self.final:
            self.zpchoice[i] = v is not None and v < 256 and (op, "zp" + mode) in M
        if self.zpchoice[i]:
            return self.emit(M[(op, "zp" + mode)], v)
        if (op, "abs" + mode) not in M:
            raise AsmError("modo no valido")
        self.emit(M[(op, "abs" + mode)], v or 0, (v or 0) >> 8)


def assemble(path):
    a = Assembler()
    a.load(path)
    a.run(False)
    a.run(True)
    return a
