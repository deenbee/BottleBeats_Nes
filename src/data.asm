; ============================================================
;  Textos y tablas fijas
; ============================================================
palette:
  .byte $0F,$0C,$16,$30, $0F,$0C,$2A,$30, $0F,$0C,$28,$30, $0F,$0C,$21,$30
  ; sprites: 0 verde/hielo, 1 cursor/oro/pocion, 2 botella clasica, 3 vino/jarra
  .byte $0F,$21,$30,$2A, $0F,$24,$30,$28, $0F,$2A,$1A,$30, $0F,$17,$30,$16
magic:   .byte "BBN1"
defnote: .byte 14, 26, 26
bits:    .byte 1,2,4,8,16,32,64,128
voff:    .byte 32,80,128          ; inicio de cada pista melodica en el patron
lane_y:  .byte 4,6,8,10,12,14,16,18,22,24,26
fld_x:   .byte 4,8,9,10,11
led_x:   .byte 24,96,168
scr_lo:  .byte <(u_seq-1), <(u_note-1), <(u_syn-1), <(u_song-1), <(u_demo-1), <(u_game-1), <(u_mix-1), <(u_roll-1), <(u_live-1)
scr_hi:  .byte >(u_seq-1), >(u_note-1), >(u_syn-1), >(u_song-1), >(u_demo-1), >(u_game-1), >(u_mix-1), >(u_roll-1), >(u_live-1)
imax:    .byte 15,15,15,15,3,15,15,15
songp_lo: .byte <s_bpm, <s_swing, <s_len, <s_plen
songp_hi: .byte >s_bpm, >s_swing, >s_len, >s_plen
songp_min: .byte 40,0,1,1
songp_max: .byte 250,15,128,16

; prioridad del canal noise: snare, clap, perc, tom, hat abierto, hat cerrado, kick. off = lugar en s_drum
nz_bit:  .byte 2,16,64,32,8,4,1
nz_lane: .byte 1,4,6,5,3,2,0
nz_off:  .byte 8,32,48,40,24,16,0
nz_use:  .byte 1,1,1,1,128,128,0
; prioridad del triangle: kick, snare, tom, clap, perc, hat abierto, hat cerrado
tr_bit:  .byte 1,2,32,16,64,8,4
tr_lane: .byte 0,1,5,4,6,3,2
tr_off:  .byte 0,8,40,32,48,24,16
; segunda pagina, por prioridad: crash, congas, cencerro, rim, clave, ride, shaker
x_bit:   .byte 32,4,8,2,1,128,64,16
x_lane:  .byte 16,13,14,12,11,18,17,15
x_off:   .byte 104,80,88,72,64,120,112,96

; envolventes: suma/resta por cuadro
atk_rate: .byte 255,128,85,64,50,42,32,25,20,16,12,10,8,6,4,3
dec_rate: .byte 128,80,56,40,30,24,19,15,12,9,7,5,4,3,2,1
penta:    .byte 0,3,5,7,10,12,15,17

ten_lo:    .byte <1, <10, <100, <1000, <10000
ten_hi:    .byte >1, >10, >100, >1000, >10000
hexd:    .byte "0123456789ABCDEF"
fxchr:   .byte "-ASVRPDNC"
notes:   .byte "C-C#D-D#E-F-F#G-G#A-A#B-"
lane_names: .byte "KICKSNARHATCHATOCLAPTOM PERCSMPLBASSSYN1SYN2RIM COWBCONHCONLSHAKCRSHRIDECLAV"
syn_names:  .byte "ATTACK  DECAY   SUST    VOLUME  DUTY    SWEEP   VIBRAT  DETUNE  "
            .byte "PRESET  NOISE   COLOR   LENGTH  VOLUME  TONE    PITCH   LENGTH  SAMPLE  ACCENT  "

t_title: .byte "BOTTLE BEATS",0
t_pat:   .byte "PAT ",0
t_tabs:  .byte "SEQ",0,"TRK",0,"ROL",0,"SYN",0,"MIX",0,"LIV",0,"SNG",0,"DEM",0,"GAM",0
t_play:  .byte "STOP",0,"PLAY",0,"SONG",0
t_steps: .byte "1   5   9   13",0
t_mute:  .byte "MUTE",0
t_help:  .byte "A:STEP  B+UP:ACCENT/NOTE",0
         .byte "A:NOTE/OFF  B+DPAD:EDIT",0
         .byte "A:LISTEN  B+DPAD:EDIT",0
         .byte "B+DPAD:EDIT  A:END OF SONG",0
         .byte "A:LOAD",0
         .byte "A:SHOOT START:MUSIC B:MENU",0
         .byte "L/R:VOLUME A:MUTE B+A:SOLO",0
         .byte "A:PLAY  UP/DOWN:CHOOSE",0
         .byte "A:RACE AGAIN  B:MENU",0
         .byte "B:BACK TO MENU",0
         .byte "A:NOTE  B+U/D:INST L/R:TRACK",0
         .byte "A:LAUNCH/MUTE B:REPEAT +DPAD",0
t_rlinst: .byte "INST ",0
help_game: .byte 7,5,7,8,9
t_trk:   .byte "   BASS     SYN1     SYN2",0
t_f0:    .byte "NOTE",0,"INSTRUMENT 0-F",0
t_fx:    .byte "NO EFFECT",0
         .byte "A ARPEGGIO  XY=SEMITONES",0
         .byte "S SLIDE  XY=SPEED",0
         .byte "V VIBRATO  X=SPEED Y=DEPTH",0
         .byte "R RETRIGGER  XY=FRAMES",0
         .byte "P PROBABILITY  Y=0-F",0
         .byte "D DUTY  Y=0-3",0
         .byte "N RANDOM NOTE  Y=RANGE 0-7",0
         .byte "C CUT  XY=FRAMES",0
t_inst:  .byte "INST   0  1  2  3  4  5  6  7",0,"INST   8  9  A  B  C  D  E  F",0
         .byte "DRUM   KI SN HC HO CP TM PC SM",0,"DRUM   RM CB CH CL SH CR RD CV",0
t_synpg: .byte "PAGE 1 OF 4: INSTRUMENTS 0-7",0,"PAGE 2 OF 4: INSTRUMENTS 8-F",0
         .byte "PAGE 3 OF 4: DRUMS",0,"PAGE 4 OF 4: MORE DRUMS",0
t_drh:   .byte "NOISE SHAPE, 0=OFF",0,"NOISE: 0=DARK F=BRIGHT",0,"NOISE: 0=SHORT F=LONG",0,"NOISE VOLUME",0
         .byte "TONE SHAPE, 0=OFF",0,"0=LOW 8=NORMAL F=HIGH",0,"TONE: 0=SHORT F=LONG",0,"SMPL: ROWS 2, 3 AND 7",0
t_syn:   .byte "0=FAST  F=SLOW",0,"0=FAST  F=SLOW",0,"LEVEL AFTER DECAY",0
         .byte "INSTRUMENT VOLUME",0,"0=12% 1=25% 2=50% 3=75%",0
         .byte "DUTY CHANGE EVERY N FRAMES",0,"VIBRATO DEPTH",0,"FINE TUNE UP",0
t_song:  .byte "BPM",0,"SWING",0,"LENGTH",0,"STEPS",0
t_inpat: .byte "IN PAT ",0
reg_lo:  .byte <901, <750, <750
reg_hi:  .byte >901, >750, >750
t_hz:    .byte "60 HZ",0,"50 HZ",0
t_page:  .byte "PAGE ",0," OF ",0,"  L/R: CHANGE",0
t_conf:  .byte "THE SONG IN MEMORY IS REPLACED",0
         .byte "SURE? PRESS A AGAIN",0
         .byte "LOADED! PRESS START TO PLAY",0
t_info:  .byte "START         PLAY / STOP",0
         .byte "              (SONG: ALL)",0
         .byte "SELECT+L/R    CHANGE TAB",0
         .byte "SELECT+U/D    CHANGE PATTERN",0
         .byte "SELECT+A      MUTE TRACK",0
         .byte "SELECT+B      COPY PATTERN",0
         .byte "SELECT+START  PASTE PATTERN",0
         .byte "SAVED AUTOMATICALLY",0
