"""Maneja el ROM dentro de Mesen (modo --testrunner): botones, memoria, capturas y registro del APU.

Usa una copia portable de Mesen en una carpeta temporal para no tocar tu configuracion.
"""
import os
import re
import shutil
import subprocess
import tempfile
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "build", "bottlebeats.nes")
SYM = {}
REGION = os.environ.get("REGION", "Ntsc")                 # Ntsc, Pal o Dendy (clon de 50 Hz)
for _l in open(os.path.join(ROOT, "build", "symbols.txt")):
    _v, _k = _l.split()
    SYM[_k] = int(_v, 16)
KEYS = dict(A="a", B="b", S="select", T="start", U="up", D="down", L="left", R="right")

LUA = r"""
local mem, dbg = emu.memType.nesMemory, emu.memType.nesDebug
local EV, LAST, APU = {%(events)s}, %(last)d, %(apu)s
local n, held, late, latemax, watch, missed = 0, {}, 0, 0, false, 0
local log = {}
local rfr, ri, frames, full, rmin, rmax = -1, 0, 0, 0, 1e9, 0
local function hex(s) return (s:gsub('.', function(c) return string.format('%%02x', c:byte()) end)) end
emu.addEventCallback(function() emu.setInput(held, 0) end, emu.eventType.inputPolled)
local video = false
emu.addMemoryCallback(function(a, v) video = v & 0x18 ~= 0 end, emu.callbackType.write, 0x2001, 0x2001)
emu.addMemoryCallback(function(a, v)
  if n < 8 or not video then return end
  local st = emu.getState()
  local s = st['ppu.scanline']
  if emu.read(%(rmode)d, dbg) ~= 0 and s >= 0 and s < 241 then      -- division de pantalla de la carrera
    if n ~= rfr then rfr, ri = n, 0; frames = frames + 1 end
    if ri %% 4 == 2 then                                            -- desplazamiento fino, en el hblank
      local p = s * 341 + st['ppu.cycle'] - (ri // 4) * 682
      if p < rmin then rmin = p end
      if p > rmax then rmax = p end
    end
    ri = ri + 1
    if ri == 208 then full = full + 1 end
    return
  end
  if s < 241 and s >= 0 then late = late + 1 end
  if s > latemax then latemax = s end
end, emu.callbackType.write, 0x2005, 0x2005)   -- ultimo paso del bloque de video
-- cuadro perdido: el NMI llega y el bucle principal no termino
emu.addMemoryCallback(function()
  if watch and emu.read(%(ready)d, dbg) == 0 then missed = missed + 1 end
end, emu.callbackType.exec, %(nmi)d, %(nmi)d)
-- linea en que la carrera termina cada etapa del cuadro (la division empieza en la 125)
local stages = {%(stages)s}
local smax, scount, slate = {}, 0, 0
for i, a in ipairs(stages) do
  smax[i] = -99
  emu.addMemoryCallback(function()
    local s = emu.getState()['ppu.scanline']
    if s > 235 then s = -5 end
    if s > smax[i] then smax[i] = s end
    if i == #stages and s > 123 then slate = slate + 1 end
  end, emu.callbackType.exec, a, a)
end
if APU then
  emu.addMemoryCallback(function(a, v) log[#log+1] = string.format('%%d %%x %%x', n, a, v) end,
    emu.callbackType.write, 0x4000, 0x4015)
end
emu.addEventCallback(function()
  n = n + 1
  local e = EV[n]
  if e then for _, x in ipairs(e) do
    if x[1] == 'k' then held = x[2]
    elseif x[1] == 'm' then watch = x[2]
    elseif x[1] == 'w' then for i, v in ipairs(x[3]) do emu.write(x[2] + i - 1, v, dbg) end
    elseif x[1] == 'p' then for i, v in ipairs(x[2]) do emu.write(i - 1, v, emu.memType.nesPaletteRam) end
    elseif x[1] == 'q' then
      local t = {}
      for i = 0, 15 do t[#t+1] = string.format('%%02x', emu.read(i, emu.memType.nesPaletteRam)) end
      print('READ ' .. x[2] .. ' ' .. table.concat(t))
    elseif x[1] == 'r' then
      local t = {}
      for i = 0, x[4] - 1 do t[#t+1] = string.format('%%02x', emu.read(x[3] + i, dbg)) end
      print('READ ' .. x[2] .. ' ' .. table.concat(t))
    elseif x[1] == 's' then print('SHOT ' .. x[2] .. ' ' .. hex(emu.takeScreenshot())) end
  end end
  if n >= LAST then
    print('LATE ' .. late .. ' ' .. latemax)
    print('MISS ' .. missed)
    print('STAG ' .. table.concat(smax, ' ') .. ' ' .. slate)
    print('RAST ' .. frames .. ' ' .. full .. ' ' .. rmin .. ' ' .. rmax)
    for i = 1, #log, 400 do print('APU ' .. table.concat(log, ';', i, math.min(#log, i + 399))) end
    emu.stop(0)
  end
end, emu.eventType.endFrame)
"""


def emulator():
    """Copia portable de Mesen (se crea una sola vez) con un control conectado.
    La memoria y el mapper arrancan en estado aleatorio, como en una consola real."""
    d = os.path.join(tempfile.gettempdir(), "bottlebeats_mesen_" + REGION.lower())
    exe = os.path.join(d, "Mesen.exe")
    if not os.path.exists(exe):
        os.makedirs(d, exist_ok=True)
        shutil.copy(os.environ.get("MESEN", os.path.join(ROOT, "Mesen.exe")), exe)
    cfg = os.path.join(d, "settings.json")
    if not os.path.exists(cfg):
        with open(cfg, "w") as f:
            f.write('{"Nes": {"Region": "' + REGION + '", "Port1": {"Type": "NesController"}, "RamPowerOnState": "Random", '
                    '"RandomizeMapperPowerOnState": true, "RandomizeCpuPpuAlignment": true}}')
    return d


def forget(name):
    """Borra el ROM y el guardado de una corrida de prueba."""
    d = emulator()
    for f in (os.path.join(d, name + ".nes"), os.path.join(d, "Saves", name + ".sav")):
        if os.path.exists(f):
            os.remove(f)


class Nes:
    def __init__(self, apu=False, skip=True):
        self.t, self.ev, self.apu, self.reads = 30, {}, apu, 0
        self.names = []
        if skip:                                          # un boton saltea la pantalla de inicio
            self.t = 14
            self.press("B")
            self.t = 75

    def _add(self, s):
        self.ev.setdefault(self.t, []).append(s)

    def wait(self, n):
        self.t += n
        return self

    def hold(self, keys, frames=3):
        """'S+R' mantiene Select y pulsa derecha (los modificadores bajan antes)."""
        *mods, last = keys.split("+")
        lua = lambda ks: "{'k',{" + ",".join(f"{KEYS[k]}=true" for k in ks) + "}}"
        if mods:
            self._add(lua(mods))
            self.t += 3
        self._add(lua(mods + [last]))
        self.t += frames
        self._add(lua(mods))
        self.t += 3
        if mods:
            self._add(lua([]))
            self.t += 3
        return self

    def press(self, *seq):
        for k in seq:
            self.hold(k)
        return self

    def read(self, name, addr, size=1):
        self._add("{'r','%s',%d,%d}" % (name, SYM.get(addr, addr), size))
        self.t += 1
        return self

    def poke(self, name, vals):
        self._add("{'w',%d,{%s}}" % (SYM.get(name, name), ",".join(map(str, vals))))
        return self

    def palette(self, vals):
        """Pisa la paleta de fondo, como al cargar un estado guardado de otra version."""
        self._add("{'p',{%s}}" % ",".join(map(str, vals)))
        return self

    def read_palette(self, name):
        self._add("{'q','%s'}" % name)
        self.t += 1
        return self

    def key(self, keys):
        """Deja pulsados esos botones hasta el proximo cambio."""
        self._add("{'k',{" + ",".join(f"{KEYS[k]}=true" for k in keys) + "}}")
        return self

    def miss(self, on):
        self._add("{'m',%s}" % ("true" if on else "false"))
        return self

    def shot(self, path):
        self.names.append(path)
        self._add("{'s','%d'}" % (len(self.names) - 1))
        self.t += 1
        return self

    def run(self, save=None):
        """save: nombre para conservar la RAM con bateria entre corridas; si no, empieza sin guardado."""
        d = emulator()
        name = save or f"run{uuid.uuid4().hex}"
        rom = os.path.join(d, name + ".nes")
        shutil.copy(ROM, rom)
        ev = ",".join(f"[{t}]={{{','.join(v)}}}" for t, v in self.ev.items())
        fd, p = tempfile.mkstemp(".lua", dir=d)
        with os.fdopen(fd, "w") as f:
            f.write(LUA % dict(events=ev, last=self.t + 2, ready=SYM["nmi_ready"], nmi=SYM["nmi"], rmode=SYM["rmode"],
                                stages=",".join(str(SYM[k]) for k in ("race_logic", "race_sprites", "race_tables", "raster")), apu="true" if self.apu else "false"))
        try:
            r = subprocess.run([os.path.join(d, "Mesen.exe"), "--testrunner", rom, p],
                               capture_output=True, text=True, timeout=45, cwd=d)
        finally:
            os.remove(p)
            if not save:
                forget(name)
        self.mem, self.log, self.late = {}, [], None
        for l in r.stdout.splitlines():
            k, _, v = l.partition(" ")
            if k == "READ":
                n, h = v.split()
                self.mem[n] = bytes.fromhex(h)
            elif k == "SHOT":
                i, h = v.split()
                open(self.names[int(i)], "wb").write(bytes.fromhex(h))
            elif k == "MISS":
                self.missed = int(v)
            elif k == "STAG":
                self.stages = tuple(map(int, v.split()))
            elif k == "RAST":
                self.raster = tuple(int(float(x)) for x in v.split())
            elif k == "LATE":
                self.late = tuple(map(int, v.split()))
            elif k == "APU":
                self.log += [(int(a), int(b, 16), int(c, 16)) for a, b, c in (x.split() for x in v.split(";"))]
        assert self.late is not None, r.stdout[-2000:] + r.stderr
        return self
