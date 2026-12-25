"""Enciende el ROM varias veces y comprueba que detecte la consola. REGION: Ntsc, Pal o Dendy."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nes import REGION, Nes

got = [Nes().read("r", "region").read("b", "base_lo", 2).run().mem for _ in range(12)]
want = (["Ntsc", "Pal", "Dendy"].index(REGION), 901 if REGION == "Ntsc" else 750)
got = {(m["r"][0], int.from_bytes(m["b"], "little")) for m in got}
assert got == {want}, (got, want)
print("ok", REGION, "detectada en 12 encendidos")
