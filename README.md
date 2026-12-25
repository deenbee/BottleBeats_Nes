<h1 align="center">Bottle Beats NES</h1>

<p align="center">
  A step sequencer and tracker that runs on the NES. Every sound comes from the original 2A03 chip.<br>
  Based on <a href="https://github.com/deenbee/BottleBeats">Bottle Beats mini</a>, the PC groovebox.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Nes/raw/main/build/bottlebeats.nes"><b>⬇ Download the ROM</b></a> ·
  <a href="#español">Español</a>
</p>

<p align="center"><img src="docs/screenshots/seq.png" alt="SEQ tab with the Drum n Bass demo" width="512"></p>

| | |
| :---: | :---: |
| <img src="docs/screenshots/note.png" width="384"><br>**NOTE**: tracker view | <img src="docs/screenshots/syn.png" width="384"><br>**SYN**: 8 instruments |
| <img src="docs/screenshots/song.png" width="384"><br>**SONG**: tempo, swing and pattern order | <img src="docs/screenshots/demo.png" width="384"><br>**DEMO**: built-in songs and controls |
| <img src="docs/screenshots/game.png" width="384"><br>**GAME**: bottles fall to the beat | |

## Features

- 8 drum rows with accents, a bass and two synths, on a 16-step grid
- 32 patterns, each 1 to 16 steps long, and songs of up to 128 positions
- 8 editable instruments and 8 effects per step
- 40 to 250 BPM, with swing
- Live use: mute tracks and queue patterns while playing
- The song is saved automatically in battery-backed RAM (one song at a time)
- Eight demos: Techno (130 BPM), Drum n Bass (174), Bottle Quest (150), Midnight Glass (112),
  Acid Bottle (138), Glass House (124), Cumbia 8 Bit (98) and Boss Breaker (168)
- Bottle game: shoot the bottles that fall to the beat of your own song

## Running it

Open `build/bottlebeats.nes` in an emulator. It is tested in Mesen 2 and starts and plays in FCEUX 2.6.6.
It has **not been tested on a real console yet**. The tempo assumes an NTSC machine.

ROM format: mapper 1 (MMC1), 32 KB PRG, 8 KB CHR, 8 KB battery-backed RAM.

## Controls

| Button | Action |
|---|---|
| Start | Play / stop. Plays the song in SONG and GAME, loops the pattern elsewhere |
| Select + left / right | Change tab |
| Select + up / down | Change pattern (A1 to D8). While looping, it starts when the current one ends |
| Select + A | Mute the track |
| Select + B, Select + Start | Copy and paste the pattern |

| Tab | A | B + D-pad |
|---|---|---|
| SEQ | Add or remove the step | Drums: accent. Melody: note (up/down) and octave (left/right) |
| NOTE | Note, OFF, empty | Change note, instrument, effect or parameter |
| SYN | Listen to the instrument | Change the value |
| SONG | End the song at that position | Change the value (left/right: by 8) |
| DEMO | Load (asks to confirm). **Replaces the song in memory** | |
| GAME | Shoot. Hold to fire on every 8th note | |

## Tracks

| Row | NES channel |
|---|---|
| KICK, TOM | Triangle with a pitch drop (the kick adds a noise click) |
| SNAR | Noise plus a short triangle hit |
| HATC, HATO, CLAP, PERC | Noise |
| SMPL | DMC: kick without accent, snare with accent |
| BASS | Triangle |
| SYN1, SYN2 | Pulse 1 and Pulse 2 |

When several rows share a channel, one wins. Noise: snare, clap, perc, open hat, closed hat, kick.
Triangle: kick, snare, tom, then bass.

## Effects (NOTE tab)

| | Effect | Parameter XY |
|---|---|---|
| A | Arpeggio | Semitones |
| S | Slide to the note | Speed |
| V | Vibrato | X speed, Y depth |
| R | Retrigger | Frames |
| P | Probability of playing | Y from 0 to F |
| D | Duty (timbre) of the step | Y from 0 to 3 |
| N | Random note, minor pentatonic | Y range from 0 to 7 |
| C | Cut the note | Frames |

## Bottle game

Press Start in the GAME tab: the sounds of the song drop the bottles. Move with left and right.

| Bottle | Points | |
|---|---|---|
| Classic (green) | 10 | |
| Wine (red) | 20 | Slow |
| Potion (pink) | 30 | Triple shot for 5 seconds |
| Ice (blue) | 20 | Slows every bottle for 4 seconds |
| Jug (brown) | 50 | Needs 3 hits |
| Gold | 100 | Rare and fast |
| Bomb (white face) | 0 | Shooting it costs one of your 3 lives: let it fall |

Every 5 hits in a row raise the multiplier, up to x8. A good bottle that reaches the floor breaks the combo.
Bottles fall faster on each of the 10 levels. The best score is saved, and loading a demo does not erase it.

## Building

Requires Python 3. The assembler is included.

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.asm`: interface. `src/audio.asm`: sound engine. `src/game.asm`: game. `src/data.asm`: text and tables
- `tools/songs.py`: the demos, as editable text
- `tools/asm6502.py`: assembler. `tools/mkchr.py`: graphics

## Tests

Build first. The tests need Windows and `Mesen.exe` in this folder, or its path in the `MESEN` variable.
They use a temporary copy and leave your settings alone.

```
python tests/test_ui.py
python tests/test_game.py
python tests/test_game.py carga
python tests/test_audio.py 0
```

`carga` checks the game under maximum load. The number, 0 to 7, picks the demo.

## Not done yet

- Converter for Bottle Beats mini songs (`.btb`)
- Editing the drum sounds on the console

## License

[MIT](LICENSE) © Danubio Rodriguez

---

## Español

Secuenciador y tracker para NES, inspirado en Bottle Beats mini. Todo el sonido sale del chip original (2A03).

- **ROM:** [`build/bottlebeats.nes`](build/bottlebeats.nes) (NTSC, mapper 1 / MMC1, 32 KB PRG, 8 KB CHR, 8 KB de RAM con batería)
- **Demos incluidas:** Techno (130 BPM), Drum n Bass (174), Bottle Quest (150), Midnight Glass (112),
  Acid Bottle (138), Glass House (124), Cumbia 8 Bit (98) y Boss Breaker (168)

### Controles

| Botón | Acción |
|---|---|
| Start | Play / stop. En SONG y GAME suena la canción; en el resto, el patrón en bucle |
| Select + izquierda / derecha | Cambiar de pestaña |
| Select + arriba / abajo | Cambiar de patrón (A1 a D8). Si está sonando, entra al terminar el actual |
| Select + A | Silenciar la pista |
| Select + B, Select + Start | Copiar y pegar el patrón |

| Pestaña | A | B + cruceta |
|---|---|---|
| SEQ | Poner o quitar el paso | Batería: acento. Melodía: nota (arriba/abajo) y octava (izquierda/derecha) |
| NOTE | Nota, OFF, vacío | Cambiar nota, instrumento, efecto o parámetro |
| SYN | Escuchar el instrumento | Cambiar el valor |
| SONG | Terminar la canción en esa posición | Cambiar el valor (izquierda/derecha: de a 8) |
| DEMO | Cargar (pide confirmar) | |
| GAME | Disparar. Mantener para disparar en cada corchea | |

La canción se guarda sola en la RAM con batería. Hay **una** en memoria: cargar una demo la reemplaza.

### Pistas

| Fila | Canal de la NES |
|---|---|
| KICK, TOM | Triangle con caída de pitch (el kick suma un click de noise) |
| SNAR | Noise y un golpe corto de triangle |
| HATC, HATO, CLAP, PERC | Noise |
| SMPL | DMC: kick sin acento, snare con acento |
| BASS | Triangle |
| SYN1, SYN2 | Pulse 1 y Pulse 2 |

Si coinciden varias filas en un canal gana una. Noise: snare, clap, perc, hat abierto, hat cerrado, kick.
Triangle: kick, snare, tom y, por último, bajo.

### Efectos (pestaña NOTE)

| | Efecto | Parámetro XY |
|---|---|---|
| A | Arpegio | Semitonos |
| S | Slide hacia la nota | Velocidad |
| V | Vibrato | X velocidad, Y profundidad |
| R | Repetir la nota | Cuadros |
| P | Probabilidad de que suene | Y de 0 a F |
| D | Duty (timbre) del paso | Y de 0 a 3 |
| N | Nota al azar, pentatónica menor | Y rango de 0 a 7 |
| C | Cortar la nota | Cuadros |

### Juego de botellas

Pulsa Start en la pestaña GAME: los sonidos de la canción sueltan las botellas. Se mueve con izquierda y derecha.

| Botella | Puntos | |
|---|---|---|
| Clásica (verde) | 10 | |
| Vino (roja) | 20 | Lenta |
| Poción (rosa) | 30 | Tiro triple por 5 segundos |
| Hielo (azul) | 20 | Frena todas las botellas por 4 segundos |
| Jarra (marrón) | 50 | Necesita 3 golpes |
| Oro | 100 | Rara y rápida |
| Bomba (cara blanca) | 0 | Dispararle cuesta una de tus 3 vidas: déjala caer |

Cada 5 aciertos seguidos sube el multiplicador, hasta x8. Una botella buena que llega al piso corta el combo.
En cada uno de los 10 niveles caen más rápido. El récord se guarda, y cargar una demo no lo borra.

### Compilar

Hace falta Python 3 con numpy:

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.asm`: interfaz. `src/audio.asm`: motor de audio. `src/game.asm`: juego. `src/data.asm`: textos y tablas
- `tools/songs.py`: las demos, en texto fácil de editar
- `tools/asm6502.py`: ensamblador. `tools/mkchr.py`: gráficos

### Pruebas

Compila antes de probar. Necesitan Windows y `Mesen.exe` en esta carpeta (o su ruta en la variable `MESEN`). Usan una copia temporal, sin tocar tu configuración.

```
python tests/test_ui.py
python tests/test_game.py
python tests/test_game.py carga
python tests/test_audio.py 0
```

`carga` prueba el juego con carga máxima. El número va de 0 a 7 y elige la demo.

### Pendiente

- Conversor de canciones de Bottle Beats mini (`.btb`)
- Edición de los sonidos de batería en la consola
- Prueba en una consola real

### Licencia

[MIT](LICENSE) © Danubio Rodriguez
