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
| <img src="docs/screenshots/splash.png" width="384"><br>Start screen | <img src="docs/screenshots/seq2.png" width="384"><br>**SEQ**: second drum page |
| <img src="docs/screenshots/note.png" width="384"><br>**TRK**: tracker view | <img src="docs/screenshots/roll.png" width="384"><br>**ROL**: piano roll |
| <img src="docs/screenshots/syn.png" width="384"><br>**SYN**: 16 instruments | <img src="docs/screenshots/mix.png" width="384"><br>**MIX**: volume, mute, solo and VU meters |
| <img src="docs/screenshots/drums.png" width="384"><br>**SYN**: drum editor | <img src="docs/screenshots/live.png" width="384"><br>**LIV**: launch patterns, mute and repeat |
| <img src="docs/screenshots/song.png" width="384"><br>**SNG**: tempo, swing and pattern order | <img src="docs/screenshots/demo.png" width="384"><br>**DEM**: built-in songs and controls |
| <img src="docs/screenshots/game.png" width="384"><br>**GAM**: Bottle Shooter, a room for each level | <img src="docs/screenshots/racer.png" width="384"><br>**GAM**: Bottle Racer, dodge bottles and pass rivals |

## Features

- 16 drum rows in two pages, with accents, a bass and two synths, on a 16-step grid
- 32 patterns, each 1 to 16 steps long, and songs of up to 128 positions
- Three ways to write notes: step grid, tracker and piano roll
- 16 editable instruments and 8 effects per step
- 40 to 250 BPM, with swing
- Mixer with volume, mute, solo and a VU meter with peak hold for each track
- Drum editor: 32 presets, 15 noise shapes, 15 tone shapes and 8 samples
- Live mode: launch patterns, mute tracks and repeat steps from one screen
- The song is saved automatically in battery-backed RAM (one song at a time)
- Seventeen demos: Techno (130 BPM), Drum n Bass (174), Bottle Quest (150), Midnight Glass (112),
  Acid Bottle (138), Glass House (124), Cumbia 8 Bit (98), Boss Breaker (168),
  Reggaeton (94), Neon Synthpop (118), Bottle Funk (106), Skylight Trance (138), Rainy Lo-Fi (80), Electro Tango (120),
  Candombe (112), Salsa Bottle (96) and Hey Bottle (104)
- Two games driven by your own song: Bottle Shooter and Bottle Racer
- Songs saved in Mesen can be turned into extra demos

## Running it

Open `build/bottlebeats.nes` in an emulator. It is tested in Mesen 2 and starts and plays in FCEUX 2.6.6.
It has **not been tested on a real console yet**.

At power-on the ROM measures the console and adjusts itself. The SNG tab shows the result next to the BPM.

| Console | Tempo | Tuning |
|---|---|---|
| NTSC, 60 Hz | Correct | Correct |
| 50 Hz clones (Dendy, PAL-N Family) | Correct | Within about 15 cents |
| European PAL, 50 Hz | Correct | Notes correct, drums slightly lower |

At 50 Hz, envelopes, effects and both games run about 17% slower, including the clock in Bottle Racer.

Any button skips the start screen. Songs saved with earlier versions still load.

ROM format: mapper 1 (MMC1), 128 KB PRG, 128 KB CHR, 8 KB battery-backed RAM.
The tests power on with random memory and mapper state, as a console would.

## Controls

| Button | Action |
|---|---|
| Start | Play / stop. Plays the song in SNG, MIX and GAM, loops the pattern elsewhere |
| Select + left / right | Change tab |
| Select + up / down | Change pattern (A1 to D8). While looping, it starts when the current one ends |
| Select + A | Mute the track |
| Select + B, Select + Start | Copy and paste the pattern |

| Tab | A | B + D-pad |
|---|---|---|
| SEQ | Add or remove the step | Drums: accent. Melody: note (up/down) and octave (left/right) |
| TRK | Note, OFF, empty | Change note, instrument, effect or parameter |
| ROL | Place the note. Again: OFF, then empty | Up/down: instrument. Left/right: track |
| SYN | Listen to the instrument or drum | Change the value |
| MIX | Mute. B + A: solo. Left / right: volume | |
| LIV | Launch the pattern, or mute the track | Hold B to repeat. The D-pad sets 1, 2, 4 or 8 steps |
| SNG | End the song at that position | Change the value (left/right: by 8) |
| DEM | Load (asks to confirm). **Replaces the song in memory** | |
| GAM | Choose a game, or ABOUT. Shooter: shoot, hold to fire on every 8th note. Racer: accelerate | Back to the menu. Racer: brake |

In SEQ and MIX, going past the top or bottom row switches between the two drum pages. SYN has four pages, side by side: instruments 0 to 7, 8 to F, and the two drum pages.
The tab bar fits eight of the nine tabs, so it scrolls: from LIV on, GAM appears and SEQ hides.
In DEM, left / right changes the page.

## Tracks

| Row | NES channel |
|---|---|
| KICK, TOM | Triangle with a pitch drop (the kick adds a noise click) |
| SNAR | Noise plus a short triangle hit |
| HATC, HATO, CLAP, PERC | Noise |
| SMPL | DMC: one sample without accent, another with accent |
| RIM | Noise and triangle |
| COWB, CONH, CONL, CLAV | Triangle |
| SHAK, CRSH, RIDE | Noise |
| BASS | Triangle |
| SYN1, SYN2 | Pulse 1 and Pulse 2 |

These are the factory sounds. The drum editor can add noise or tone to any row except SMPL.

When several rows share a channel, one wins. The first drum page wins over the second, and all drums win over the bass.
The exception is the crash: closed hats, open hats and the kick click do not cut it.

## Drum editor (SYN tab, pages 3 and 4)

Each column is a drum row. PRESET loads a ready-made sound, and an asterisk next to its name means you changed it.
While stopped, every change is played.

| Row | What it sets |
|---|---|
| NOISE, COLOR, LENGTH, VOLUME | Noise shape (0 = off), dark to bright, short to long, level |
| TONE, PITCH, LENGTH | Triangle shape (0 = off), low to high in steps of two semitones, short to long |

In SMPL you choose the SAMPLE for normal steps, the one for ACCENT steps, and the PITCH.
Samples: kick, snare, bass, orchestra hit, voice "hey", glass, timbale and scratch. The sounds are saved with the song.

## Live mode (LIV tab)

- **Patterns:** the green one is playing and the arrow marks the next one, which starts when the current one ends. Dark ones are empty. If the song was playing, launching a pattern leaves it
- **Tracks:** A mutes or unmutes. A light shows each hit
- **Repeat:** while you hold B, the last steps loop. On release, the music continues where it would have been

## Mixer

The meters show the level each track really gets from the chip: if the snare takes the noise channel, the hat does not light up.
KICK, TOM, SMPL, COWB, CONH, CONL, CLAV and BASS have no volume setting (shown as `-`), because the triangle and DMC channels do not have one.
They can be muted. The volumes are saved with the song.

## Effects (TRK tab)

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

## Bottle Shooter

Pick it in the GAM tab and press Start: the sounds of the song drop the bottles. Move with left and right.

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
Bottles fall faster on each of the 10 levels. Each level has its own room, up to six, and seven characters walk through them.
The best score is saved, and loading a demo does not erase it.

## Bottle Racer

A race in perspective, in the style of the 16-bit classics. Pick it in the GAM tab: the song starts and its sounds bring the bottles.

- **Drive:** A accelerates, B brakes, left and right steer. Curves push the car outwards and the grass slows it down.
- **Bottles:** dodging one gives 10 points. Hitting one costs most of your speed.
- **Rivals:** yellow and green cars, and speakers on wheels that jump to the beat. Passing one gives 50 points; bumping into it slows you down.
- **Gold bottle:** 100 points and 2.5 seconds of turbo.
- **Checkpoints:** 500 points, more time and a new landscape. Each stage has tighter curves and more bottles.
- **Finish:** the race ends when the clock reaches zero. The best score is saved.
- **Start** pauses the music. **Select + left / right** leaves the race.

During the race the SMPL track plays on noise and triangle, because sample playback would disturb the road drawing.

## Turning a song into a demo

Songs made in Mesen can be added to the ROM. Close Mesen, or save a state, and run:

```
python tools/sav2demo.py                          # finds saved songs and describes them
python tools/sav2demo.py song.mss "MY SONG"       # adds it to demos/
python tools/build.py
```

It only reads the save file. A demo can carry up to 8 custom instruments and its own drum sounds, and only the patterns used in SNG are kept.

## Building

Requires Python 3. The assembler is included.

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.asm`: interface. `src/audio.asm`: sound engine. `src/game.asm`: Bottle Shooter. `src/race.asm`: Bottle Racer. `src/mixer.asm`: mixer. `src/roll.asm`: piano roll. `src/live.asm`: live mode. `src/rooms.asm`: rooms and characters. `src/splash.asm`: start screen. `src/data.asm`: text and tables
- `tools/songs.py`: the demos, as editable text. `tools/drums.py`: drum shapes, presets and samples
- `tools/asm6502.py`: assembler. `tools/mkchr.py`, `tools/mkrace.py`, `tools/rooms.py`, `tools/walker.py`, `tools/splash.py`: graphics

## Tests

Build first. The tests need Windows and `Mesen.exe` in this folder, or its path in the `MESEN` variable.
They use a temporary copy and leave your settings alone.

```
python tests/test_ui.py
python tests/test_mix.py
python tests/test_perc.py
python tests/test_drums.py
python tests/test_live.py
python tests/test_roll.py
python tests/test_rooms.py
python tests/test_sav.py
python tests/test_region.py
python tests/test_game.py
python tests/test_game.py carga
python tests/test_race.py
python tests/test_race.py carga
python tests/test_audio.py 0
```

`carga` checks each game under maximum load. The number, 0 to 16, picks the demo.
Set the `REGION` variable to `Ntsc`, `Pal` or `Dendy` to emulate each console.

## Not done yet

- Converter for Bottle Beats mini songs (`.btb`)

## Support the project

If you enjoy Bottle Beats, you can support its development with a donation: [PayPal](https://www.paypal.com/paypalme/dnbstartrek).

## License

[MIT](LICENSE) © Danubio Rodriguez

---

## Español

Secuenciador y tracker para NES, inspirado en Bottle Beats mini. Todo el sonido sale del chip original (2A03).

- **ROM:** [`build/bottlebeats.nes`](build/bottlebeats.nes) (mapper 1 / MMC1, 128 KB PRG, 128 KB CHR, 8 KB de RAM con batería)
- **Demos incluidas:** Techno (130 BPM), Drum n Bass (174), Bottle Quest (150), Midnight Glass (112),
  Acid Bottle (138), Glass House (124), Cumbia 8 Bit (98), Boss Breaker (168),
  Reggaeton (94), Neon Synthpop (118), Bottle Funk (106), Skylight Trance (138), Rainy Lo-Fi (80), Electro Tango (120),
  Candombe (112), Salsa Bottle (96) y Hey Bottle (104)
- **Batería:** 16 filas en dos páginas, con editor de sonidos, 32 presets y 8 samples
- **Modo en vivo:** lanzar patrones, silenciar pistas y repetir pasos desde una sola pantalla
- **Notas:** se escriben en la grilla, en el tracker o en el piano roll, con 16 instrumentos
- **Pantalla de inicio:** se salta con cualquier botón
- **Canciones de versiones anteriores:** se siguen cargando

### Consolas de 50 y 60 Hz

Al encender, el ROM mide la consola y se ajusta solo. La pestaña SNG muestra el resultado junto al BPM.

| Consola | Tempo | Afinación |
|---|---|---|
| NTSC, 60 Hz | Correcto | Correcta |
| Clones de 50 Hz (Dendy, Family PAL-N) | Correcto | A menos de unos 15 cents |
| PAL europea, 50 Hz | Correcto | Notas correctas, batería un poco más grave |

A 50 Hz, las envolventes, los efectos y los dos juegos van cerca de un 17% más lentos, incluido el reloj de Bottle Racer.

### Controles

| Botón | Acción |
|---|---|
| Start | Play / stop. En SNG, MIX y GAM suena la canción; en el resto, el patrón en bucle |
| Select + izquierda / derecha | Cambiar de pestaña |
| Select + arriba / abajo | Cambiar de patrón (A1 a D8). Si está sonando, entra al terminar el actual |
| Select + A | Silenciar la pista |
| Select + B, Select + Start | Copiar y pegar el patrón |

| Pestaña | A | B + cruceta |
|---|---|---|
| SEQ | Poner o quitar el paso | Batería: acento. Melodía: nota (arriba/abajo) y octava (izquierda/derecha) |
| TRK | Nota, OFF, vacío | Cambiar nota, instrumento, efecto o parámetro |
| ROL | Poner la nota. De nuevo: OFF y después vacío | Arriba/abajo: instrumento. Izquierda/derecha: pista |
| SYN | Escuchar el instrumento o el golpe | Cambiar el valor |
| MIX | Silenciar. B + A: solo. Izquierda / derecha: volumen | |
| LIV | Lanzar el patrón, o silenciar la pista | Mantener B: repetir. La cruceta elige 1, 2, 4 u 8 pasos |
| SNG | Terminar la canción en esa posición | Cambiar el valor (izquierda/derecha: de a 8) |
| DEM | Cargar (pide confirmar) | |
| GAM | Elegir juego, o ABOUT. Shooter: disparar, mantener para disparar en cada corchea. Racer: acelerar | Volver al menú. Racer: frenar |

La canción se guarda sola en la RAM con batería. Hay **una** en memoria: cargar una demo la reemplaza.

En SEQ y MIX, al pasar la fila de arriba o la de abajo se cambia de página de batería. SYN tiene cuatro páginas, una al lado de la otra: instrumentos 0 a 7, 8 a F, y las dos de batería.
En la barra entran ocho de las nueve pestañas, así que se corre: de LIV en adelante aparece GAM y se esconde SEQ.
En DEM, izquierda / derecha cambia de página.

### Pistas

| Fila | Canal de la NES |
|---|---|
| KICK, TOM | Triangle con caída de pitch (el kick suma un click de noise) |
| SNAR | Noise y un golpe corto de triangle |
| HATC, HATO, CLAP, PERC | Noise |
| SMPL | DMC: un sample sin acento y otro con acento |
| RIM | Noise y triangle |
| COWB, CONH, CONL, CLAV | Triangle |
| SHAK, CRSH, RIDE | Noise |
| BASS | Triangle |
| SYN1, SYN2 | Pulse 1 y Pulse 2 |

Esos son los sonidos de fábrica. El editor puede sumar ruido o tono a cualquier fila, menos a SMPL.

Si coinciden varias filas en un canal gana una. La primera página de batería le gana a la segunda, y toda la batería le gana al bajo.
La excepción es el crash: los hats y el click del kick no lo cortan.

### Editor de batería (pestaña SYN, páginas 3 y 4)

Cada columna es una fila de batería. PRESET carga un sonido listo; el asterisco junto al nombre indica que lo cambiaste.
Con la música parada, cada cambio se escucha.

| Fila | Qué cambia |
|---|---|
| NOISE, COLOR, LENGTH, VOLUME | Forma del ruido (0 = nada), de oscuro a brillante, de corto a largo, nivel |
| TONE, PITCH, LENGTH | Forma del triangle (0 = nada), de grave a agudo de a dos semitonos, de corto a largo |

En SMPL se elige el sample de los pasos normales (SAMPLE), el de los acentos (ACCENT) y la afinación (PITCH).
Samples: kick, snare, bajo, golpe de orquesta, voz "hey", vidrio, timbal y scratch. Los sonidos se guardan con la canción.

### Modo en vivo (pestaña LIV)

- **Patrones:** el verde es el que suena y la flecha marca el próximo, que entra al terminar el actual. Los oscuros están vacíos. Si sonaba la canción, lanzar un patrón la deja
- **Pistas:** A silencia o vuelve a activar. Una luz muestra cada golpe
- **Repetición:** mientras mantienes B se repiten los últimos pasos. Al soltar, la música sigue donde estaría

### Mixer

Los medidores muestran el nivel que cada pista recibe de verdad del chip: si el snare ocupa el canal noise, el hat no se enciende.
KICK, TOM, SMPL, COWB, CONH, CONL, CLAV y BASS no tienen volumen (aparecen con `-`), porque los canales triangle y DMC no lo permiten.
Sí se pueden silenciar. Los volúmenes se guardan con la canción.

### Efectos (pestaña TRK)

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

### Bottle Shooter

Elígelo en la pestaña GAM y pulsa Start: los sonidos de la canción sueltan las botellas. Se mueve con izquierda y derecha.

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
En cada uno de los 10 niveles caen más rápido. Cada nivel tiene su sala, hasta seis, y siete personajes las cruzan caminando.
El récord se guarda, y cargar una demo no lo borra.

### Bottle Racer

Una carrera en perspectiva, al estilo de los clásicos de 16 bits. Elígelo en la pestaña GAM: arranca la canción y sus sonidos traen las botellas.

- **Manejo:** A acelera, B frena, izquierda y derecha doblan. Las curvas empujan el auto hacia afuera y el pasto lo frena.
- **Botellas:** esquivar una da 10 puntos. Chocarla te quita casi toda la velocidad.
- **Rivales:** autos amarillos y verdes, y parlantes con ruedas que saltan al ritmo. Pasar a uno da 50 puntos; chocarlo te frena.
- **Botella dorada:** 100 puntos y 2,5 segundos de turbo.
- **Puntos de control:** 500 puntos, más tiempo y otro paisaje. Cada etapa tiene curvas más cerradas y más botellas.
- **Final:** la carrera termina cuando el reloj llega a cero. El récord queda guardado.
- **Start** pausa la música. **Select + izquierda / derecha** sale de la carrera.

Durante la carrera, la pista SMPL suena con noise y triangle, porque los samples alterarían el dibujo de la ruta.

### Pasar una canción a demo

Las canciones hechas en Mesen se pueden agregar al ROM. Cierra Mesen, o guarda un estado, y ejecuta:

```
python tools/sav2demo.py                               # busca canciones guardadas y las describe
python tools/sav2demo.py cancion.mss "MI CANCION"      # la agrega a demos/
python tools/build.py
```

Solo lee el archivo guardado. Una demo lleva hasta 8 instrumentos propios y sus sonidos de batería, y solo los patrones que se usan en SNG.

### Compilar

Hace falta Python 3 con numpy:

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.asm`: interfaz. `src/audio.asm`: motor de audio. `src/game.asm`: Bottle Shooter. `src/race.asm`: Bottle Racer. `src/mixer.asm`: mixer. `src/roll.asm`: piano roll. `src/live.asm`: modo en vivo. `src/rooms.asm`: salas y personajes. `src/splash.asm`: pantalla de inicio. `src/data.asm`: textos y tablas
- `tools/songs.py`: las demos, en texto fácil de editar. `tools/drums.py`: formas, presets y samples de batería
- `tools/asm6502.py`: ensamblador. `tools/mkchr.py`, `tools/mkrace.py`, `tools/rooms.py`, `tools/walker.py`, `tools/splash.py`: gráficos

### Pruebas

Compila antes de probar. Necesitan Windows y `Mesen.exe` en esta carpeta (o su ruta en la variable `MESEN`). Usan una copia temporal, sin tocar tu configuración.

```
python tests/test_ui.py
python tests/test_mix.py
python tests/test_perc.py
python tests/test_drums.py
python tests/test_live.py
python tests/test_roll.py
python tests/test_rooms.py
python tests/test_sav.py
python tests/test_region.py
python tests/test_game.py
python tests/test_game.py carga
python tests/test_race.py
python tests/test_race.py carga
python tests/test_audio.py 0
```

`carga` prueba cada juego con carga máxima. El número va de 0 a 16 y elige la demo.
La variable `REGION` (`Ntsc`, `Pal` o `Dendy`) elige qué consola se emula.

### Pendiente

- Conversor de canciones de Bottle Beats mini (`.btb`)
- Prueba en una consola real

### Colaborar

Si te gusta Bottle Beats, puedes apoyar su desarrollo con una donación: [PayPal](https://www.paypal.com/paypalme/dnbstartrek).

### Licencia

[MIT](LICENSE) © Danubio Rodriguez
