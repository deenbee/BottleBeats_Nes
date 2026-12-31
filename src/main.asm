; ============================================================
;  BOTTLE BEATS NES  -  secuenciador + tracker para NES (NTSC)
;  Mapper 1 (MMC1), 128 KB PRG, 128 KB CHR, 8 KB RAM con bateria
;  Bancos: 0 interfaz y Bottle Shooter, 1 Bottle Racer, 2 pantalla de inicio, 3 salas,
;  4 a 6 demos, 7 fijo en $C000: bucle principal, NMI, audio, textos y samples
; ============================================================

; botones
B_A = $80
B_B = $40
B_SEL = $20
B_ST = $10
B_U = $08
B_D = $04
B_L = $02
B_R = $01

; colores de texto (desplazamiento de tile)
WHITE = 0
GRAY = 64                  ; azul petroleo: solo lo vacio o apagado; el resto de los textos va en blanco
RED = 128

; efectos
FX_ARP = 1
FX_SLD = 2
FX_VIB = 3
FX_RTG = 4
FX_PRB = 5
FX_DTY = 6
FX_RND = 7
FX_CUT = 8

PATSIZE = 176
LANE2 = 11                 ; las filas de la segunda pagina de bateria son 11 a 18 en el motor

.zeropage
; --- compartido ---
nmi_ready: .res 1
frame:     .res 1
play:      .res 1          ; 0 parado, 1 patron, 2 cancion
a_start:   .res 1
stop_req:  .res 1
cur_pat:   .res 1
mute_d:    .res 1          ; silencio de las 8 filas de bateria
mute_m:    .res 1          ; silencio de bajo/synth1/synth2
mute_x:    .res 1          ; silencio de la segunda pagina de bateria
a_step:    .res 1
a_pat:     .res 1
a_pos:     .res 1
vis_step:  .res 1
vis_pat:   .res 1
vis_pos:   .res 1
pv_req:    .res 1          ; $FF nada, 0-7 bateria, 8-10 melodia, 11-18 segunda pagina
pv_note:   .res 1
pv_inst:   .res 1
pv_par:    .res 1
; --- audio (solo NMI) ---
aptr:      .res 2
nptr:      .res 2
tptr:      .res 2
acc_lo:    .res 1
acc_hi:    .res 1
thr_lo:    .res 1
thr_hi:    .res 1
at0:       .res 1
at1:       .res 1
at_note:   .res 1
at_inst:   .res 1
at_par:    .res 1
tg_lo:     .res 1
tg_hi:     .res 1
rng:       .res 1
n_on:      .res 1
n_pos:     .res 1
n_att:     .res 1
t_on:      .res 1
t_pos:     .res 1
n_col:     .res 1          ; color, avance por cuadro (x 32), resto y volumen x 16 del ruido
n_rate:    .res 1
n_acc:     .res 1
n_lvl:     .res 1
t_mul:     .res 1          ; factor del periodo x 64, avance y resto del triangle
t_rate:    .res 1
t_acc:     .res 1
n_lane:    .res 1          ; fila que ocupa cada canal, para los vumetros
n_vol:     .res 1
t_lane:    .res 1
dmc_t:     .res 1
xptr:      .res 2          ; segunda pagina de bateria del patron que suena
d_used:    .res 1          ; en este paso: bit 0 ruido, bit 1 triangle, bit 7 ruido con un hat
region:    .res 1          ; 0 NTSC 60 Hz, 1 PAL 50 Hz, 2 clon de 50 Hz (Dendy / PAL-N)
base_lo:   .res 1          ; cuadros por segundo x 15
base_hi:   .res 1
; --- principal ---
ptr:       .res 2
dptr:      .res 2          ; pasos de la pagina de bateria que se ve
drpg:      .res 1          ; esa pagina
sptr:      .res 2
tmp0:      .res 1
tmp1:      .res 1
tmp2:      .res 1
tmp3:      .res 1
col:       .res 1
pad:       .res 1
padprev:   .res 1
new:       .res 1
rep:       .res 1
scr:       .res 1          ; 0 SEQ 1 TRK 2 SYN 3 SONG 4 DEMO 5 GAME 6 MIX 7 ROL 8 LIV
dscan:     .res 1
line:      .res 1
lstep:     .res 1
lplen:     .res 1
lbit:      .res 1
oamx:      .res 1
confirm:   .res 1
wasplay:   .res 1
rl_new:    .res 1          ; ROL: hay que centrar la vista
trkbar:    .res 1          ; TRK: paso resaltado, $FF ninguno

.bss
v_stage:   .res 3          ; 0 nada, 1 ataque, 2 caida, 3 soltar
v_lvl:     .res 3
v_note:    .res 3
v_inst:    .res 3
v_fx:      .res 3
v_par:     .res 3
v_perl:    .res 3
v_perh:    .res 3
v_duty:    .res 3
v_time:    .res 3
v_arp:     .res 3
v_rt:      .res 3
v_sw:      .res 3
v_vph:     .res 3
v_gate:    .res 3
v_outl:    .res 3
v_outh:    .res 3
v_vol:     .res 3
lasthi:    .res 3
led:       .res 19
lb_hi:     .res 2
lb_lo:     .res 2
dirty:     .res 32         ; 30 filas de texto y 2 de atributos
curx:      .res 9
cury:      .res 9
last_note: .res 3
last_inst: .res 3
clip_ok:   .res 1
dnum:      .res 1          ; patrones de la demo que se carga
lv_len:    .res 1          ; LIV: pasos que se repiten, 0-3 = 1, 2, 4, 8
lv_pat:    .res 1          ; el patron que figura como sonando
rp_req:    .res 1          ; repetir N pasos, 0 = no
rp_on:     .res 1          ; motor: la repeticion en curso, desde que paso y en que patron
rp_start:  .res 1
rp_pat:    .res 1
tcnt:      .res 1          ; pestanas dibujadas

LBUF = $0300               ; dos lineas de 32 tiles
OAM = $0200
PER_LO = $0500             ; periodos de nota para esta consola
PER_HI = $0580

.sram
s_magic:   .res 4
s_bpm:     .res 1
s_swing:   .res 1
s_len:     .res 1
s_pad:     .res 1
s_name:    .res 8
s_inst0:   .res 64         ; instrumentos 0-7 como vienen en la cabecera (ver s_inst)
s_plen:    .res 32         ; pasos de cada patron
s_mix:     .res 11         ; atenuacion de cada pista, 0 = volumen maximo
           .res 5
s_order:   .res 128
.org $6200
s_pat:     .res 5632       ; 32 patrones x 176 bytes
.org $7800
clip:      .res 176

.code
; ------------------------------------------------------------
;  Arranque
; ------------------------------------------------------------
start:
  sei
  cld
  ldx #$40
  stx $4017
  ldx #$FF
  txs
  inx
  stx $2000
  stx $2001
  stx $4010
  bit $2002
@w1:
  bit $2002
  bpl @w1
  lda #0
  tax
@clr:
  sta $00,x
  sta $0100,x
  sta $0300,x
  sta $0400,x
  sta $0500,x
  sta $0600,x
  sta $0700,x
  inx
  bne @clr
  lda #<BUILD              ; firma de esta version (ver nmi)
  sta SIG
  lda #>BUILD
  sta SIG+1
  lda #$F0
@oam:
  sta OAM,x
  inx
  bne @oam
@w2:
  bit $2002
  bpl @w2
  jsr go_splash
  ; paletas
  lda #$3F
  sta $2006
  lda #$00
  sta $2006
  tax
@pal:
  lda palette,x
  sta $2007
  inx
  cpx #32
  bne @pal
  ; limpiar pantalla
  lda #$20
  sta $2006
  lda #$00
  sta $2006
  tax
  ldy #8
@nt:
  sta $2007
  inx
  bne @nt
  dey
  bne @nt
  jsr detect
  ; variables
  jsr race_best
  lda #$FF
  sta palq
  sta pv_req
  sta lasthi
  sta lasthi+1
  sta lasthi+2
  sta g_room
  sta trkbar
  lda #$5A
  sta rng
  ldx #2
@ln:
  lda defnote,x
  sta last_note,x
  txa
  sta last_inst,x
  dex
  bpl @ln
  ; APU
  lda #$0F
  sta $4015
  lda #$08
  sta $4001
  sta $4005
  lda #$30
  sta $4000
  sta $4004
  sta $400C
  lda #$80
  sta $4008
  lda #64
  sta $4011
  ; cancion guardada?
  ldx #3
@mg:
  lda s_magic,x
  cmp magic,x
  bne @nosong
  dex
  bpl @mg
  lda i_mag                ; guardada antes de la 1.4: 8 instrumentos y una pagina de bateria
  cmp #'1'
  bne @in
  lda i_mag+1
  cmp #'6'
  beq @i16
@in:
  jsr inst_init
@i16:
  lda x_mag
  cmp #'P'
  bne @xn
  lda x_mag+1
  cmp #'2'
  beq @dr
@xn:
  jsr ext_clear
@dr:
  lda d_mag                ; guardada antes de la 1.5: bateria fija
  cmp #'D'
  bne @dn
  lda d_mag+1
  cmp #'1'
  beq @ok
@dn:
  jsr drum_init
  jmp @ok
@nosong:
  lda #0
  jsr load_demo
@ok:
  jsr all_dirty
  bit $2002
  lda #0
  sta $2005
  sta $2005
  lda #$88                 ; NMI, sprites en $1000
  sta $2000
  jmp main

; ------------------------------------------------------------
; Mide cuanto dura un cuadro para saber que consola es
detect:
  jsr count_frame          ; sincroniza
@again:
  jsr count_frame
  cpy #14                  ; leer $2002 justo al cambiar puede perder un cuadro
  bcs @again
  ldx #0
  cpy #10                  ; vueltas/256: 9 NTSC, 10 PAL, 11 clon de 50 Hz
  bcc @set
  inx
  cpy #11
  bcc @set
  inx
@set:
  stx region
  lda reg_lo,x
  sta base_lo
  lda reg_hi,x
  sta base_hi
  ldy #75
  cpx #1
  beq @pal
@nt:
  lda per_lo,y
  sta PER_LO,y
  lda per_hi,y
  sta PER_HI,y
  dey
  bpl @nt
  rts
@pal:                      ; la PAL europea tiene el reloj 7% mas lento
  lda pal_lo,y
  sta PER_LO,y
  lda pal_hi,y
  sta PER_HI,y
  dey
  bpl @pal
  rts

.align 64                  ; el bucle no debe cruzar de pagina: son 12 ciclos exactos
count_frame:
  ldx #0
  ldy #0
@w:
  inx
  bne @s
  iny
@s:
  bit $2002
  bpl @w
  rts

.bank 7
; ------------------------------------------------------------
;  Bucle principal
; ------------------------------------------------------------
main:
  lda nmi_ready
  bne main
  lda rmode
  beq @text
  jmp !race_frame
@text:
  lda frame                ; refresca la paleta: un estado guardado puede traer otra
  and #31
  bne @np
  lda palcur
  sta palq
@np:
  jsr read_pad
  jsr !update
  lda rmode                ; recien empieza la carrera
  beq @spr
  jmp main
@spr:
  jsr !room_check
  jsr !sprites
  jsr !draw_lines
  jsr !vu_frame
  lda #1
  sta nmi_ready
  jmp main

; Lectura repetida: el DMC puede corromper una lectura del control
read_pad:
  lda pad
  sta padprev
  jsr pad_once
@again:
  lda tmp0
  sta tmp1
  jsr pad_once
  lda tmp0
  cmp tmp1
  bne @again
  sta pad
  lda padprev
  eor #$FF
  and pad
  sta new
  ; repeticion de la cruceta
  lda pad
  and #$0F
  beq @norep
  sta tmp1
  lda padprev
  and #$0F
  cmp tmp1
  bne @norep
  inc rep
  lda rep
  cmp #18
  bcc @done
  lda #14
  sta rep
  lda tmp1
  ora new
  sta new
@done:
  rts
@norep:
  lda #0
  sta rep
  rts

pad_once:
  lda #1
  sta $4016
  sta tmp0
  lsr a
  sta $4016
@l:
  lda $4016
  and #3
  cmp #1
  rol tmp0
  bcc @l
  rts

.bank 0
; ------------------------------------------------------------
;  Logica de la interfaz
; ------------------------------------------------------------
update:
  lda rl_new
  beq @nr
  lda #0
  sta rl_new
  lda scr
  cmp #7
  bne @nr
  jsr roll_focus
  jsr roll_dirty
@nr:
  jsr trk_follow
  jsr live_frame
  ; el estado de reproduccion cambia el encabezado
  lda play
  cmp wasplay
  beq @same
  sta wasplay
  jsr head_dirty
  jsr msg_dirty
@same:
  ; en modo cancion la vista sigue al patron que suena
  lda play
  cmp #2
  bne @nofollow
  lda vis_pat
  cmp cur_pat
  beq @nofollow
  sta cur_pat
  jsr pat_dirty
@nofollow:
  lda pad
  and #B_SEL
  bne sel_combo
  lda new
  and #B_ST
  beq @nostart
  jmp toggle_play
@nostart:
  lda scr
  cmp #5
  jeq games                ; los juegos corren en todos los cuadros
  lda new
  bne @key
  rts
@key:
  ldx scr
  lda scr_hi,x
  pha
  lda scr_lo,x
  pha
  rts                      ; salta a la pantalla

; TRK: el paso que suena va resaltado
trk_follow:
  lda scr
  cmp #1
  bne @x
  ldx #$FF
  lda play
  beq @s
  lda vis_pat
  cmp cur_pat
  bne @s
  ldx vis_step
@s:
  cpx trkbar
  beq @x
  lda #1
  ldy trkbar
  bmi @n
  sta dirty+7,y
@n:
  stx trkbar
  cpx #0
  bmi @x
  sta dirty+7,x
@x:
  rts

games:
  lda g_mode
  bne @1
  jmp u_gmenu
@1:
  cmp #3
  bne @2
  jmp u_result
@2:
  cmp #4
  bne @3
  lda new                  ; ABOUT: A o B vuelve al menu
  and #B_A+B_B
  bne @menu
  rts
@3:
  lda new
  and #B_B
  bne @menu
  jmp u_game
@menu:
  jmp to_menu

sel_combo:
  lda new
  and #B_R
  beq @1
  ldy scr
  ldx tab_next,y
  jmp @setscr
@1:
  lda new
  and #B_L
  beq @2
  ldy scr
  ldx tab_prev,y
@setscr:
  stx scr
  stx rl_new
  lda #0
  sta confirm
  sta scrx
  jmp all_dirty
@2:
  lda play                 ; en modo cancion el patron lo elige la cancion
  cmp #2
  beq @4
  lda new
  and #B_U
  beq @3
  lda cur_pat
  clc
  adc #1
  jmp @setpat
@3:
  lda new
  and #B_D
  beq @4
  lda cur_pat
  sec
  sbc #1
@setpat:
  and #31
  sta cur_pat
  jmp pat_dirty
@4:
  lda new
  and #B_A
  beq @5
  jmp toggle_mute
@5:
  lda new
  and #B_B
  beq @6
  ; copiar patron
  jsr set_ptr
  ldy #0
@cp:
  lda (ptr),y
  sta clip,y
  iny
  cpy #PATSIZE
  bne @cp
  jsr clip_ptr
@cp2:
  lda (sptr),y
  sta clip2,y
  dey
  bpl @cp2
  lda #1
  sta clip_ok
  rts
@6:
  lda new
  and #B_ST
  beq @7
  lda clip_ok
  beq @7
  jsr set_ptr
  ldy #0
@ps:
  lda clip,y
  sta (ptr),y
  iny
  cpy #PATSIZE
  bne @ps
  jsr clip_ptr
@ps2:
  lda clip2,y
  sta (sptr),y
  dey
  bpl @ps2
  jmp pat_dirty
@7:
  rts

clip_ptr:                  ; sptr = segunda pagina del patron, Y = 31
  ldx cur_pat
  lda pat2_lo,x
  sta sptr
  lda pat2_hi,x
  sta sptr+1
  ldy #31
  rts

toggle_mute:
  lda scr
  beq @seq
  ldx rl_trk
  cmp #7
  beq @rol
  ldx cury+6
  cmp #6
  beq @mx
  cmp #1
  bne @no
  lda curx+1               ; pantalla NOTE: pista de la columna
  jsr div5
  jmp @mel
@rol:
  txa
  bpl @mel
@seq:
  ldx cury
@mx:
  cpx #8
  bcs @m2
  lda bits,x
  bit drpg
  bmi @p2
  eor mute_d
  sta mute_d
  jmp all_dirty
@p2:
  eor mute_x
  sta mute_x
  jmp all_dirty
@m2:
  txa
  sec
  sbc #8
@mel:
  tax
  lda bits,x
  eor mute_m
  sta mute_m
  jmp all_dirty
@no:
  rts

.bank 7
toggle_play:
  lda play
  beq @go
  jmp stop_all
@go:
  lda #0
  sta a_step
  lda scr
  ldx #0
  cmp #7
  beq @pt
  cmp #8
  beq @pt
  cmp #5                   ; en GAME y MIX suena la cancion desde el principio
  bcs @pos
  cmp #3
  beq @song
@pt:
  lda cur_pat
  sta a_pat
  ldx #1
  bne @run
@song:
  ldx #0
  lda cury+3
  cmp #4
  bcc @pos
  jsr order_idx
  cpx s_len
  bcc @pos
  ldx #0
@pos:
  stx a_pos
  lda s_order,x
  sta a_pat
  ldx #2
@run:
  lda #1
  sta a_start
  lda a_pat
  sta vis_pat
  lda a_pos
  sta vis_pos
  stx play
  rts

stop_all:
  lda #0
  sta play
  lda #1
  sta stop_req
  rts

; X = posicion de la cancion bajo el cursor
order_idx:
  lda cury+3
  sec
  sbc #4
  asl a
  asl a
  asl a
  clc
  adc curx+3
  tax
  rts

; A/5 -> A, resto en tmp3
div5:
  ldx #0
@l:
  cmp #5
  bcc @d
  sbc #5
  inx
  bne @l
@d:
  sta tmp3
  txa
  rts

set_ptr:
  ldx cur_pat
  lda pat_lo,x
  sta ptr
  lda pat_hi,x
  sta ptr+1
  lda drpg
  bne @p2
  lda ptr
  sta dptr
  lda ptr+1
  sta dptr+1
  rts
@p2:
  lda pat2_lo,x
  sta dptr
  lda pat2_hi,x
  sta dptr+1
  rts

; fila A de la pantalla (0-10) -> fila del motor (0-18). Conserva X e Y
lane_ix:
  cmp #8
  bcs @x
  bit drpg
  bpl @x
  adc #LANE2               ; C = 0
@x:
  rts

.bank 0
; Mueve el cursor. tmp0 = max x, tmp1 = max y. Da la vuelta en los bordes.
move:
  ldx scr
  lda new
  and #B_U
  beq @1
  dec cury,x
  bpl @1
  lda tmp1
  sta cury,x
@1:
  lda new
  and #B_D
  beq @2
  inc cury,x
  lda tmp1
  cmp cury,x
  bcs @2
  lda #0
  sta cury,x
@2:
  lda new
  and #B_L
  beq @3
  dec curx,x
  bpl @3
  lda tmp0
  sta curx,x
@3:
  lda new
  and #B_R
  beq @4
  inc curx,x
  lda tmp0
  cmp curx,x
  bcs @4
  lda #0
  sta curx,x
@4:
  rts

; mueve el cursor en SEQ y MIX. Al pasar de la ultima fila o de la primera cambia la pagina de bateria
lane_move:
  ldx scr
  lda cury,x
  sta tmp2
  jsr move
  lda cury,x
  sec
  sbc tmp2
  cmp #10
  beq @t
  cmp #$F6                 ; -10
  bne @x
@t:
  lda drpg
  eor #$80
  sta drpg
  jmp all_dirty
@x:
  rts

; --- pantalla SEQ -------------------------------------------
u_seq:
  jsr set_ptr
  lda pad
  and #B_B
  bne @bmod
  lda #15
  sta tmp0
  lda #10
  sta tmp1
  jsr lane_move
  lda new
  bmi @a
  lda #1                   ; la nota bajo el cursor se muestra a la derecha
  sta dirty+22
  sta dirty+24
  sta dirty+26
  rts
@a:
  ldx cury
  cpx #8
  bcs @mel
  ldy curx
  lda (dptr),y
  eor bits,x
  sta (dptr),y
  and bits,x
  bne @prev
  tya                      ; al quitar el paso se quita el acento
  ora #16
  tay
  lda bits,x
  eor #$FF
  and (dptr),y
  sta (dptr),y
  jmp seq_row_dirty
@prev:
  lda play
  bne @np
  txa
  jsr lane_ix
  sta pv_req
@np:
  jmp seq_row_dirty
@mel:
  txa
  sec
  sbc #8
  tax
  lda voff,x
  clc
  adc curx
  tay
  jsr toggle_note
  jmp seq_row_dirty
@bmod:
  lda cury
  cmp #8
  bcs @bm
  ; acento en baterias
  lda new
  and #B_U+B_D
  beq @x
  ldx cury
  ldy curx
  lda (dptr),y
  and bits,x
  beq @x
  tya
  ora #16
  tay
  lda (dptr),y
  eor bits,x
  sta (dptr),y
  lda play
  bne @np2
  txa
  jsr lane_ix
  sta pv_req
@np2:
  jmp seq_row_dirty
@x:
  rts
@bm:
  sbc #8
  tax
  lda voff,x
  clc
  adc curx
  tay
  jsr change_note
  jmp seq_row_dirty

seq_row_dirty:
  ldx cury
  ldy lane_y,x
  lda #1
  sta dirty,y
  sta dirty+1,y
  sta dirty+28
  rts

; Pone o quita la nota. X = pista, Y = posicion en el patron
toggle_note:
  lda (ptr),y
  beq @put
  lda #0
  sta (ptr),y
  jsr plus16
  lda #0
  sta (ptr),y
  jsr plus16
  lda #0
  sta (ptr),y
  rts
@put:
  lda last_note,x
  sta (ptr),y
  sta pv_note
  jsr plus16
  lda last_inst,x
  sta (ptr),y
  sta pv_inst
  jsr plus16
  lda #0
  sta (ptr),y
  sta pv_par
preview_x:
  lda play
  bne @n
  txa
  clc
  adc #8
  sta pv_req
@n:
  rts

plus16:
  tya
  clc
  adc #16
  tay
  rts

; Cambia la nota con la cruceta. X = pista, Y = posicion
change_note:
  lda (ptr),y
  cmp #2
  bcc @x
  sta tmp2
  lda new
  and #B_U
  beq @1
  inc tmp2
@1:
  lda new
  and #B_D
  beq @2
  dec tmp2
@2:
  lda new
  and #B_R
  beq @3
  lda tmp2
  clc
  adc #12
  sta tmp2
@3:
  lda new
  and #B_L
  beq @4
  lda tmp2
  sec
  sbc #12
  sta tmp2
@4:
  lda tmp2
  cmp #2                   ; validas 2..61
  bcc @x
  cmp #62
  bcs @x
  sta (ptr),y
  sta last_note,x
  sta pv_note
  jsr plus16
  lda (ptr),y
  sta pv_inst
  jsr plus16
  lda (ptr),y
  sta pv_par
  jmp preview_x
@x:
  rts

; --- pantalla NOTE (tracker) --------------------------------
u_note:
  jsr set_ptr
  lda pad
  and #B_B
  bne @edit
  lda #14
  sta tmp0
  lda #15
  sta tmp1
  jsr move
  lda new
  bmi @a
  jmp note_dirty
@a:
  jsr note_cell
  lda tmp3
  bne @zero
  lda (ptr),y              ; nota -> OFF -> vacio -> nota
  beq @tg
  cmp #1
  beq @tg
  lda #1
  sta (ptr),y
  jmp note_dirty
@tg:
  jsr toggle_note
  jmp note_dirty
@zero:
  cmp #1
  bne @z2
  jsr plus16
  lda (ptr),y
  and #$F0
  sta (ptr),y
  jmp note_dirty
@z2:
  jsr plus16
  lda (ptr),y
  and #$0F
  sta (ptr),y
  jsr plus16
  lda #0
  sta (ptr),y
  jmp note_dirty
@edit:
  jsr note_cell
  lda tmp3
  bne @f1
  jsr change_note
  jmp note_dirty
@f1:
  ldx #0                   ; delta: arriba/derecha +1, abajo/izquierda -1
  lda new
  and #B_U+B_R
  beq @d1
  ldx #1
@d1:
  lda new
  and #B_D+B_L
  beq @d2
  ldx #$FF
@d2:
  stx tmp2
  lda tmp3
  cmp #1
  bne @f2
  jsr plus16               ; instrumento 0-F
  lda (ptr),y
  clc
  adc tmp2
  and #15
  sta tmp0
  lda (ptr),y
  and #$F0
  ora tmp0
  sta (ptr),y
  pha
  lda curx+1
  jsr div5
  tax
  pla
  and #15
  sta last_inst,x
  jmp note_dirty
@f2:
  cmp #2
  bne @f3
  jsr plus16               ; efecto 0-8
  lda (ptr),y
  lsr a
  lsr a
  lsr a
  lsr a
  clc
  adc tmp2
  bpl @p
  lda #8
@p:
  cmp #9
  bcc @q
  lda #0
@q:
  asl a
  asl a
  asl a
  asl a
  sta tmp0
  lda (ptr),y
  and #$0F
  ora tmp0
  sta (ptr),y
  jmp note_dirty
@f3:
  jsr plus16
  jsr plus16
  lda tmp3
  cmp #3
  bne @f4
  lda tmp2                 ; nibble alto
  asl a
  asl a
  asl a
  asl a
  clc
  adc (ptr),y
  sta (ptr),y
  jmp note_dirty
@f4:
  lda (ptr),y
  clc
  adc tmp2
  and #$0F
  sta tmp0
  lda (ptr),y
  and #$F0
  ora tmp0
  sta (ptr),y
note_dirty:
  ldx cury+1
  lda #1
  sta dirty+7,x
  sta dirty+25
  rts

; X = pista, Y = posicion en patron, tmp3 = campo 0-4
note_cell:
  lda curx+1
  jsr div5
  tax
  lda voff,x
  clc
  adc cury+1
  tay
  rts

; --- pantalla SYN (instrumentos) ----------------------------
u_syn:                     ; cuatro paginas: instrumentos 0-7 y 8-F, y las dos de bateria
  lda pad
  and #B_B
  bne @edit
  lda #31
  sta tmp0
  lda #7
  sta tmp1
  lda curx+2
  pha
  jsr move
  pla
  eor curx+2
  beq @same
  sta tmp0
  lda #1                   ; las etiquetas de la columna SMPL son otras
  sta dirty+10
  sta dirty+12
  lda tmp0
  and #$18
  beq @same
  jmp all_dirty
@same:
  lda new
  bmi @prev
  jmp @dirty
@prev:
  jsr syn_lane
  bcc @drum
  lda curx+2
  sta pv_inst
  lda #0
  sta pv_par
  lda #38                  ; C-5
  sta pv_note
  lda #9
  sta pv_req
  rts
@drum:
  cmp #8                   ; en el motor la segunda pagina empieza en LANE2
  bcc @d1
  adc #LANE2-9             ; C = 1
@d1:
  sta pv_req
  rts
@edit:
  lda new
  and #B_U+B_D+B_L+B_R
  bne @e1
  rts
@e1:
  jsr syn_lane
  bcc @ed
  lda curx+2
  asl a
  asl a
  asl a
  clc
  adc cury+2
  tax
  ldy cury+2
  lda new
  and #B_U+B_R
  beq @1
  lda s_inst,x
  cmp imax,y
  bcs @1
  inc s_inst,x
@1:
  lda new
  and #B_D+B_L
  beq @dirty
  lda s_inst,x
  beq @dirty
  dec s_inst,x
@dirty:
  lda cury+2
  asl a
  tax
  lda #1
  sta dirty+8,x
  sta dirty+25
  rts
@ed:                       ; A = fila de bateria
  sta tmp0
  asl a
  asl a
  asl a
  tay                      ; Y = su lugar en s_drum
  ora cury+2
  tax
  lda #15
  sta tmp1
  lda cury+2
  bne @par
  lda #31
  sta tmp1
@par:
  lda tmp0
  cmp #7
  bne @chg
  jsr smp_row              ; SMPL: solo los dos samples y la afinacion
  bcs @rts
  cmp #6
  beq @chg
  lda #NSMP-1
  sta tmp1
@chg:
  lda new
  and #B_U+B_R
  beq @dn
  lda s_drum,x
  cmp tmp1
  bcs @rts
  inc s_drum,x
  bcc @done
@dn:
  lda s_drum,x
  beq @rts
  dec s_drum,x
@done:
  lda play                 ; parado, cada cambio se escucha
  bne @np
  tya
  pha
  lda tmp0
  jsr @drum
  pla
  tay
@np:
  lda cury+2
  bne @dirty
  jsr pre_ix               ; preset nuevo: sus 7 parametros
  lda #7
  sta tmp1
@cp:
  lda dr_pre+1,x
  sta s_drum+1,y
  inx
  iny
  dec tmp1
  bne @cp
  jmp all_dirty
@rts:
  rts

; C = 1: la columna es un instrumento. C = 0: A = fila de bateria, 0 a 15
syn_lane:
  lda curx+2
  cmp #16
  bcs @d
  sec
  rts
@d:
  and #15
  clc
  rts
; en la columna SMPL, C = 0 si la fila cury+2 (queda en A) se usa
smp_row:
  lda cury+2
smp_row_a:
  cmp #6
  beq @y
  cmp #1
  beq @y
  cmp #2
  beq @y
  sec
  rts
@y:
  clc
  rts
; X = lugar en dr_pre del preset de la fila en s_drum+Y
pre_ix:
  lda s_drum,y
  asl a
  asl a
  asl a
  tax
  rts

; --- pantalla SONG ------------------------------------------
u_song:
  lda pad
  and #B_B
  bne @edit
  lda #7
  sta tmp0
  lda #19
  sta tmp1
  jsr move
  lda new
  bpl @x
  lda cury+3               ; A en una posicion: la cancion termina ahi
  cmp #4
  bcc @x
  jsr order_idx
  inx
  stx s_len
  jmp all_dirty
@x:
  rts
@edit:
  ldx #0
  lda new
  and #B_U
  beq @1
  ldx #1
@1:
  lda new
  and #B_D
  beq @2
  ldx #$FF
@2:
  lda new
  and #B_R
  beq @3
  ldx #8
@3:
  lda new
  and #B_L
  beq @4
  ldx #$F8
@4:
  stx tmp2
  lda cury+3
  cmp #4
  bcs @order
  tay
  lda songp_lo,y
  sta sptr
  lda songp_hi,y
  sta sptr+1
  ldy #0
  lda cury+3
  cmp #3
  bne @ap
  ldy cur_pat              ; STEPS es por patron
@ap:
  lda (sptr),y
  bit tmp2
  bmi @neg
  clc
  adc tmp2
  bcs @x
  ldx cury+3
  cmp songp_max,x
  bcc @put
  beq @put
  lda songp_max,x
@put:
  sta (sptr),y
  jmp all_dirty
@neg:
  clc
  adc tmp2
  bcc @min
  ldx cury+3
  cmp songp_min,x
  bcs @put
@min:
  ldx cury+3
  lda songp_min,x
  jmp @put
@order:
  jsr order_idx
  lda s_order,x
  clc
  adc tmp2
  and #31
  sta s_order,x
  lda cury+3
  clc
  adc #5
  tax
  lda #1
  sta dirty,x
  rts

; --- pantalla DEMO ------------------------------------------
u_demo:
  lda new
  and #$0F
  beq @a
  ldx #0
  stx confirm
  ldx cury+4
  lsr a
  bcs @right
  lsr a
  bcs @left
  lsr a
  bcs @down
  dex
  bpl @set
  ldx #NDEMOS
  bne @set
@down:
  inx
  cpx #NDEMOS+1
  bcc @set
  ldx #0
  beq @set
@left:
  txa
  sbc #8                   ; C = 1
  bcc @a
  tax
  bcs @set
@right:
  txa                      ; pagina siguiente, si hay
  and #$F8
  cmp #NDEMOS&$F8
  bcs @a
  txa
  adc #8
  tax
  cpx #NDEMOS+1
  bcc @set
  ldx #NDEMOS
@set:
  stx cury+4
  ldx #12
  lda #1
@l:
  sta dirty+4,x
  dex
  bpl @l
  rts
@a:
  lda new
  bpl @x
  lda confirm
  cmp #1
  beq @load
  lda #1
  sta confirm
  sta dirty+16
@x:
  rts
@load:
  lda cury+4
  jsr load_demo
  lda #2
  sta confirm
  jmp all_dirty

.bank 7
; Carga la demo A (NDEMOS = cancion vacia) en la RAM con bateria
load_demo:
  pha
  jsr stop_all
  lda #0
  sta s_magic              ; si se apaga a mitad de la carga no queda una cancion rota
  sta mute_d
  sta mute_m
  sta mute_x
  sta drpg
  sta cur_pat
  sta vis_pat
  sta vis_pos
  sta cury+3
  sta curx+3
  lda #$62
  sta ptr+1
  lda #0
  sta ptr
  tay
  ldx #$16                 ; 22 paginas: $6200-$77FF
@clr:
  sta (ptr),y
  iny
  bne @clr
  inc ptr+1
  dex
  bne @clr
  jsr ext_clear
  pla
  tax
  lda demo_b,x
  jsr bank_set
  lda demo_lo,x
  sta sptr
  lda demo_hi,x
  sta sptr+1
  lda demo_n,x
  sta tmp0
  sta dnum
  ldy #4
@hd:
  lda (sptr),y
  sta $6000,y
  iny
  bne @hd
  inc sptr+1
  lda #$00
  sta ptr
  lda #$62
  sta ptr+1
@pat:
  lda tmp0
  beq @end
  ldy #0
@pl:
  lda (sptr),y
  sta (ptr),y
  iny
  cpy #PATSIZE
  bne @pl
  lda #PATSIZE
  jsr @step
  dec tmp0
  jmp @pat
@end:
  lda s_pad                ; bit 0: trae la segunda pagina de bateria y sus volumenes; bit 1: los sonidos
  sta tmp1
  lda #0
  sta s_pad
  sta d_mag
  lsr tmp1
  bcc @one
  sta ptr
  lda #>s_pat2
  sta ptr+1
  lda dnum
  sta tmp0
@p2:
  ldy #31
@pb:
  lda (sptr),y
  sta (ptr),y
  dey
  bpl @pb
  lda #32
  jsr @step
  dec tmp0
  bne @p2
  ldy #7
@m2:
  lda (sptr),y
  sta s_mix2,y
  dey
  bpl @m2
  lda #8
  jsr @step
@one:
  lda tmp1
  beq @fac
  ldy #127
@ds:
  lda (sptr),y
  sta s_drum,y
  dey
  bpl @ds
@fac:
  lda #0
  jsr bank_set
  lda tmp1
  bne @own
  jsr drum_init
@own:
  jsr drum_mark
  ldx #3
@mg:
  lda magic,x
  sta s_magic,x
  dex
  bpl @mg
  jmp inst_init
@step:                     ; origen y destino avanzan A
  tay
  clc
  adc sptr
  sta sptr
  bcc @c1
  inc sptr+1
@c1:
  tya
  clc
  adc ptr
  sta ptr
  bcc @c2
  inc ptr+1
@c2:
  rts

; segunda pagina de bateria vacia y a todo volumen
ext_clear:
  ldx #0
  txa
@l:
  sta s_pat2,x
  sta s_pat2+256,x
  sta s_pat2+512,x
  sta s_pat2+768,x
  inx
  bne @l
  ldx #7
@m:
  sta s_mix2,x
  dex
  bpl @m
  lda #'P'
  sta x_mag
  lda #'2'
  sta x_mag+1
  rts

; los sonidos de bateria de fabrica: presets 0 a 15, y los samples en SMPL
drum_init:
  ldx #127
@l:
  lda !dr_pre,x            ; el banco 0 esta puesto
  sta s_drum,x
  dex
  bpl @l
  ldx #7
@s:
  lda !smp_def,x
  sta s_drum+56,x
  dex
  bpl @s
drum_mark:
  lda #'D'
  sta d_mag
  lda #'1'
  sta d_mag+1
  rts

; los 16 instrumentos: 0-7 de la cabecera de la cancion y 8-F de fabrica
inst_init:
  ldx #63
@l:
  lda s_inst0,x
  sta s_inst,x
  lda def_inst,x
  sta s_inst+64,x
  dex
  bpl @l
  lda #'1'
  sta i_mag
  lda #'6'
  sta i_mag+1
  rts

; --- marcas de redibujado -----------------------------------
all_dirty:
  ldx #31
  lda #1
@l:
  sta dirty,x
  dex
  bpl @l
  rts
head_dirty:
  lda #1
  sta dirty+1
  sta dirty+2
  rts
pat_dirty:                 ; cambio de patron
  jsr head_dirty
  lda scr
  cmp #2
  bcc all_dirty
  cmp #7
  bne @s
  lda #1                   ; el bucle principal vuelve a centrar el piano roll
  sta rl_new
  bne all_dirty
@s:
  cmp #3
  bne @x
  lda #1
  sta dirty+7
@x:
  rts

.bank 0
; ------------------------------------------------------------
;  Dibujo: hasta 2 lineas de texto por cuadro
; ------------------------------------------------------------
draw_lines:
  lda #0
  sta line
@next:
  ldy #32
@find:
  ldx dscan
  inx
  cpx #32
  bcc @ok
  ldx #0
@ok:
  stx dscan
  lda dirty,x
  bne @draw
  dey
  bne @find
  rts
@draw:
  lda #0
  sta dirty,x
  ; direccion en la tabla de nombres
  ldy line
  txa
  lsr a
  lsr a
  lsr a
  ora #$20
  sta lb_hi,y
  txa
  asl a
  asl a
  asl a
  asl a
  asl a
  sta lb_lo,y
  ; limpiar
  jsr line_x
  ldy #32
  lda #0
@cl:
  sta LBUF,x
  inx
  dey
  bne @cl
  sta col
  lda dscan
  jsr build
  inc line
  lda line
  cmp #2
  bcc @next
  rts

; X = inicio de la linea actual en LBUF
line_x:
  lda line
  asl a
  asl a
  asl a
  asl a
  asl a
  tax
  rts
; X = columna A
at_x:
  sta tmp0
  jsr line_x
  txa
  clc
  adc tmp0
  tax
  rts

; caracter ASCII en A
putc:
  sec
  sbc #32
  bit g_room               ; en un cuarto solo hay letras blancas
  bpl putt
  clc
  adc col
putt:
  sta LBUF,x
  inx
  rts
; texto en sptr terminado en 0
puts:
  ldy #0
@l:
  lda (sptr),y
  beq @x
  jsr putc
  iny
  bne @l
@x:
  rts
puthex:
  and #$0F
  tay
  lda hexd,y
  jmp putc
; A en decimal, 3 cifras
putdec:
  ldy #'0'
@h:
  cmp #100
  bcc @h2
  sbc #100
  iny
  bne @h
@h2:
  pha
  tya
  jsr putc
  pla
  ldy #'0'
@t:
  cmp #10
  bcc @t2
  sbc #10
  iny
  bne @t
@t2:
  pha
  tya
  jsr putc
  pla
  clc
  adc #'0'
  jmp putc
; patron A como A1..D8
putpat:
  pha
  lsr a
  lsr a
  lsr a
  clc
  adc #'A'
  jsr putc
  pla
  and #7
  clc
  adc #'1'
  jmp putc
; texto numero Y de la tabla en sptr (cadenas separadas por 0)
skipstr:
  cpy #0
  beq @x
  sty tmp1
@s:
  ldy #0
@l:
  lda (sptr),y
  beq @e
  iny
  bne @l
@e:
  iny
  tya
  clc
  adc sptr
  sta sptr
  bcc @n
  inc sptr+1
@n:
  dec tmp1
  bne @s
@x:
  rts

build:
  cmp #1
  jeq b_title
  cmp #2
  jeq b_tabs
  cmp #28
  jeq b_help
  cmp #30
  jcs b_attr
  cmp #3
  bcs @c
  rts
@c:
  ldx scr
  beq @seq
  dex
  jeq b_note
  dex
  jeq b_syn
  dex
  jeq b_song
  dex
  jeq b_demo
  dex
  jeq b_game
  dex
  jeq b_mix
  dex
  jeq b_roll
  jmp b_live
@seq:
  jmp b_seq

b_title:
  lda #RED
  sta col
  lda #1
  jsr at_x
  lda #<t_title
  sta sptr
  lda #>t_title
  sta sptr+1
  jsr puts
  lda #WHITE
  sta col
  inx
  lda #<t_pat
  sta sptr
  lda #>t_pat
  sta sptr+1
  jsr puts
  lda #WHITE
  sta col
  lda cur_pat
  jsr putpat
  inx
  lda s_bpm
  jsr putdec
  inx
  lda #<t_play
  sta sptr
  lda #>t_play
  sta sptr+1
  ldy play
  jsr skipstr
  jmp puts

b_tabs:
  lda g_room               ; el juego usa toda la pantalla
  bmi @on
  rts
@on:
  lda #1
  jsr at_x
  lda #<t_tabs
  sta sptr
  lda #>t_tabs
  sta sptr+1
  stx tmp3
  ldy #0                   ; entran ocho de las nueve: de LIV en adelante se esconde SEQ
  lda scr
  cmp #8
  beq @far
  cmp #3
  bcc @near
  cmp #6
  bcs @near
@far:
  iny
@near:
  sty tmp2
  jsr skipstr
@l:
  ldx tmp2
  lda tab_ord,x
  ldx tmp3
  ldy #WHITE
  cmp scr
  bne @g
  ldy #RED
@g:
  sty col
  jsr puts
  inx
  stx tmp3
  ldy #1
  jsr skipstr
  inc tmp2
  inc tcnt
  lda tcnt
  and #7
  bne @l
  rts

b_help:
  lda #WHITE
  sta col
  lda #<t_help
  sta sptr
  lda #>t_help
  sta sptr+1
  ldy scr
  cpy #8
  bne @q
  ldy #11
@q:
  cpy #7
  bne @r
  ldy #10
@r:
  cpy #5
  bne @h
  ldx g_mode
  ldy help_game,x
@h:
  jsr skipstr
  lda #1
  jsr at_x
  jmp puts

; --- SEQ -----------------------------------------------------
b_seq:
  lda dscan
  cmp #3
  bne @lanes
  lda #WHITE
  sta col
  lda #8
  jsr at_x
  lda #<t_steps
  sta sptr
  lda #>t_steps
  sta sptr+1
  jsr puts
  jmp page_tag
@lanes:
  sec
  sbc #4
  cmp #16
  bcc @drum
  cmp #18
  bcc @blank
  sbc #2                   ; dos filas vacias separan baterias y melodia
  cmp #22
  bcs @blank
@drum:
  sta tmp2                 ; tmp2 bit 0 = mitad de abajo
  lsr a
  sta tmp1                 ; fila 0-10
  jmp @go
@blank:
  rts
@go:
  jsr set_ptr
  ldx cur_pat
  lda s_plen,x
  sta lplen
  lda tmp2
  and #1
  sta tmp2
  bne @cells
  ; nombre de la fila
  lda tmp1
  jsr lane_label
  lda tmp1
  jsr is_muted
  beq @cells
  lda #RED
  sta col
  lda #25
  jsr at_x
  lda #<t_mute
  sta sptr
  lda #>t_mute
  sta sptr+1
  jsr puts
@cells:
  lda #8
  jsr at_x
  lda #0
  sta lstep
  ldy tmp1
  cpy #8
  bcs @mel
  lda bits,y
  sta lbit
@dl:
  ldy lstep
  lda (dptr),y
  and lbit
  beq @off
  tya
  ora #16
  tay
  lda (dptr),y
  and lbit
  beq @on
  lda #198
  bne @put
@on:
  lda #196
@put:
  ora tmp2
  jsr putt
  inc lstep
  lda lstep
  cmp #16
  bcc @dl
  rts
@off:
  jsr off_tile
  jmp @put
@mel:
  lda voff-8,y
  sta lbit
@ml:
  lda lstep
  clc
  adc lbit
  tay
  lda (ptr),y
  beq @moff
  lda #202
  bne @mput
@moff:
  jsr off_tile
@mput:
  ora tmp2
  jsr putt
  inc lstep
  lda lstep
  cmp #16
  bcc @ml
  ; nota bajo el cursor
  lda tmp2
  bne @x
  lda tmp1
  cmp cury
  bne @x
  jsr is_muted
  bne @x
  lda #WHITE
  sta col
  lda lbit
  clc
  adc curx
  tay
  lda #25
  jsr at_x
  lda (ptr),y
  ldy tmp1
  dey
  dey
  dey
  dey
  dey
  dey
  dey
  dey
  jmp putnote
@x:
  rts

page_tag:                  ; pagina de bateria
  lda #WHITE
  sta col
  lda #2
  jsr at_x
  lda drpg
  asl a
  lda #'1'
  adc #0
  jsr putc
  lda #'/'
  jsr putc
  lda #'2'
  jmp putc

; nombre de la fila tmp1 en la columna 2, con el color de su paleta, o gris si esta en silencio
lane_label:
  lda tmp1
  jsr is_muted
  beq @c
  lda #GRAY
  bne @w
@c:
  lda #RED
@w:
  sta col
  lda #2
  jsr at_x
  lda tmp1
  jsr lane_ix
  asl a
  asl a
  tay
  lda #4
  sta tmp3
@nm:
  lda lane_names,y
  jsr putc
  iny
  dec tmp3
  bne @nm
  rts

off_tile:
  lda lstep
  cmp lplen
  bcs @dim
  and #4
  beq @a
  lda #194
  rts
@a:
  lda #192
  rts
@dim:
  lda #200
  rts

; A = fila 0-10. Devuelve A=0 si suena
is_muted:
  tay
  cpy #8
  bcs @m
  lda bits,y
  bit drpg
  bmi @p2
  and mute_d
  rts
@p2:
  and mute_x
  rts
@m:
  lda bits-8,y
  and mute_m
  rts

; escribe la nota A (0 vacio, 1 OFF); Y = pista (0 = bajo, una octava menos)
putnote:
  cmp #1
  beq @off
  bcs @n
  lda #'-'
  jsr putc
  lda #'-'
  jsr putc
  lda #'-'
  jmp putc
@off:
  lda #'O'
  jsr putc
  lda #'F'
  jsr putc
  lda #'F'
  jmp putc
@n:
  sbc #2
  cpy #1                   ; C=1 si no es el bajo
  ldy #'1'
  bcc @o
  iny
@o:
  cmp #12
  bcc @d
  sbc #12
  iny
  bne @o
@d:
  sty tmp0
  asl a
  tay
  lda notes,y
  jsr putc
  lda notes+1,y
  jsr putc
  lda tmp0
  jmp putc

; --- NOTE ----------------------------------------------------
b_note:
  lda dscan
  cmp #5
  bne @1
  lda #RED
  sta col
  lda #1
  jsr at_x
  lda #<t_trk
  sta sptr
  lda #>t_trk
  sta sptr+1
  jmp puts
@1:
  cmp #25
  bne @2
  ; explicacion del campo
  lda #WHITE
  sta col
  jsr set_ptr
  jsr note_cell
  ldx tmp3
  cpx #2
  bcs @fx
  lda #<t_f0
  sta sptr
  lda #>t_f0
  sta sptr+1
  ldy tmp3
  jmp @say
@fx:
  jsr plus16
  lda (ptr),y
  lsr a
  lsr a
  lsr a
  lsr a
  tay
  lda #<t_fx
  sta sptr
  lda #>t_fx
  sta sptr+1
@say:
  jsr skipstr
  lda #2
  jsr at_x
  jmp puts
@2:
  sec
  sbc #7
  cmp #16
  bcc @row
  rts
@row:
  sta lstep
  jsr set_ptr
  lda lstep
  ldy #GRAY
  and #3
  bne @c
  ldy #WHITE
@c:
  lda lstep
  cmp trkbar
  bne @c2
  ldy #RED
@c2:
  sty col
  lda #1
  jsr at_x
  lda lstep
  clc
  adc #1
  ldy #'0'
  cmp #10
  bcc @nn
  sbc #10
  iny
@nn:
  pha
  tya
  jsr putc
  pla
  clc
  adc #'0'
  jsr putc
  lda #0
  sta tmp1                 ; pista
@trk:
  inx
  ldy tmp1
  lda bits,y
  and mute_m
  beq @nm
  lda #GRAY
@nm:
  sta col
  lda voff,y
  clc
  adc lstep
  sta lbit
  tay
  lda (ptr),y
  bne @full
  ldy #GRAY
  sty col
@full:
  ldy lstep                ; paso que suena: todo con el color de la pista
  cpy trkbar
  bne @nb
  ldy #RED
  sty col
@nb:
  ldy tmp1
  jsr putnote
  ldy lbit
  jsr plus16
  sty lbit
  lda (ptr),y
  sta tmp2
  inx
  lda col                  ; el instrumento, con el color de la pista si hay nota
  pha
  bne @ig
  lda #RED
  sta col
@ig:
  lda tmp2
  jsr puthex
  pla
  sta col
  lda tmp2
  lda tmp2
  lsr a
  lsr a
  lsr a
  lsr a
  beq @nofx
  pha
  lda #RED
  sta col
  pla
@nofx:
  tay
  lda fxchr,y
  jsr putc
  ldy lbit
  jsr plus16
  lda (ptr),y
  pha
  lsr a
  lsr a
  lsr a
  lsr a
  jsr puthex
  pla
  jsr puthex
  inc tmp1
  lda tmp1
  cmp #3
  bcc @trk
  rts

; --- SYN -----------------------------------------------------
b_syn:
  lda #WHITE
  sta col
  lda dscan
  cmp #4
  beq @pg
  cmp #6
  bne @1
  lda #<t_inst
  ldx #>t_inst
  bne @hd
@pg:
  lda #<t_synpg
  ldx #>t_synpg
@hd:
  sta sptr
  stx sptr+1
  lda curx+2
  lsr a
  lsr a
  lsr a
  tay
  jsr skipstr
@puts1:
  lda #1
  jsr at_x
  jmp puts
@1:
  cmp #25
  jeq syn_help
@2:
  sec
  sbc #8
  cmp #16
  bcs @x
  lsr a
  bcs @x
  sta tmp2                 ; parametro
  lda #1
  jsr at_x
  lda tmp2
  asl a
  asl a
  asl a
  tay
  jsr syn_lane
  bcs @nm0
  pha
  tya
  adc #64                  ; C = 0
  tay
  pla
  cmp #7                   ; SMPL: sus dos primeros numeros se llaman distinto
  bne @nm0
  lda tmp2
  beq @nm0
  cmp #3
  bcs @nm0
  tya
  adc #56
  tay
@nm0:
  lda #6
  sta tmp3
@nm:
  lda syn_names,y
  jsr putc
  iny
  dec tmp3
  bne @nm
  lda #RED
  sta col
  inx
  lda #8
  sta tmp3
  lda curx+2
  and #8
  asl a
  asl a
  asl a
  ora tmp2
  sta tmp2
  lda curx+2
  cmp #16
  bcs @dr
@v:
  ldy tmp2
  lda s_inst,y
  jsr puthex
  inx
  inx
  lda tmp2
  clc
  adc #8
  sta tmp2
  dec tmp3
  bne @v
@x:
  rts
@dr:
  ldy tmp2
  tya
  and #7
  beq @num
  tya
  lsr a
  lsr a
  lsr a
  cmp #7
  bne @hx
  tya
  and #7
  jsr smp_row_a
  bcs @no
@hx:
  lda s_drum,y
  jsr puthex
  jmp @sp
@num:                      ; el preset, con dos cifras
  cpy #56
  beq @no
  lda s_drum,y
  ldy #'0'
@tn:
  cmp #10
  bcc @un
  sbc #10
  iny
  bne @tn
@un:
  pha
  tya
  jsr putc
  pla
  jsr puthex
  inx
  jmp @nx
@no:
  lda #'-'
  jsr putc
@sp:
  inx
  inx
@nx:
  lda tmp2
  clc
  adc #8
  sta tmp2
  dec tmp3
  bne @dr
  rts

; renglon de ayuda: que es el parametro, o el nombre del preset o del sample
syn_help:
  ldy cury+2
  jsr syn_lane
  lda #<t_syn
  ldx #>t_syn
  bcs @str
  jsr syn_lane
  cmp #7
  beq @smp
  tya
  beq @pre
  dey
  lda #<t_drh
  ldx #>t_drh
@str:
  sta sptr
  stx sptr+1
  jsr skipstr
@puts:
  lda #2
  jsr at_x
  jmp puts
@smp:
  jsr smp_row
  ldy #7
  bcs @drh
  cmp #6
  beq @drh6
  tay
  lda s_drum+56,y
  tay
  lda #<smp_names
  ldx #>smp_names
  bne @str
@drh6:
  ldy #5
@drh:
  lda #<t_drh
  ldx #>t_drh
  bne @str
@pre:
  jsr syn_lane
  asl a
  asl a
  asl a
  sta tmp3
  tay
  lda s_drum,y
  tay
  lda #<dr_names
  ldx #>dr_names
  sta sptr
  stx sptr+1
  jsr skipstr
  jsr @puts
  ldy tmp3                 ; * = cambiado a mano
  stx tmp3
  jsr pre_ix
  lda #7
  sta tmp1
@cmp:
  lda s_drum+1,y
  cmp dr_pre+1,x
  bne @star
  inx
  iny
  dec tmp1
  bne @cmp
  rts
@star:
  ldx tmp3
  inx
  lda #'*'
  jmp putc

; --- SONG ----------------------------------------------------
b_song:
  lda dscan
  sec
  sbc #4
  cmp #4
  bcs @ord
  sta tmp2
  lda #1
  jsr at_x
  lda #<t_song
  sta sptr
  lda #>t_song
  sta sptr+1
  ldy tmp2
  jsr skipstr
  jsr puts
  lda #RED
  sta col
  lda #8
  jsr at_x
  ldy tmp2
  lda songp_lo,y
  sta sptr
  lda songp_hi,y
  sta sptr+1
  cpy #3
  beq @st
  ldy #0
  lda (sptr),y
  jsr putdec
  lda tmp2
  jne @x
  lda #WHITE                ; junto al BPM: frecuencia detectada
  sta col
  inx
  lda #<t_hz
  sta sptr
  lda #>t_hz
  sta sptr+1
  ldy region
  beq @hz
  ldy #1
@hz:
  jsr skipstr
  jmp puts
@st:
  ldy cur_pat
  lda (sptr),y
  jsr putdec
  lda #WHITE
  sta col
  inx
  lda #<t_inpat
  sta sptr
  lda #>t_inpat
  sta sptr+1
  jsr puts
  lda cur_pat
  jmp putpat
@ord:
  sbc #5
  cmp #16
  bcs @x
  asl a
  asl a
  asl a
  sta tmp2                 ; primera posicion de la fila
  tay                      ; numero de posicion: apagado despues del final
  lda #WHITE
  cpy s_len
  bcc @num
  lda #GRAY
@num:
  sta col
  lda #1
  jsr at_x
  lda tmp2
  clc
  adc #1
  jsr putdec
  inx
  lda #8
  sta tmp3
@l:
  ldy tmp2
  lda #WHITE
  cpy s_len
  bcc @in
  lda #GRAY
@in:
  sta col
  bcs @dash
  lda s_order,y
  jsr putpat
  jmp @n
@dash:
  lda #'-'
  jsr putc
  lda #'-'
  jsr putc
@n:
  inx
  inc tmp2
  dec tmp3
  bne @l
@x:
  rts

; --- DEMO ----------------------------------------------------
b_demo:
  lda dscan
  cmp #4
  beq @page
  cmp #16
  beq @msg
  cmp #18
  jcs @info
  sbc #4                   ; C=0: resta 5
  cmp #8
  jcs @x
  sta tmp1
  lda cury+4
  and #$F8
  ora tmp1
  cmp #NDEMOS+1
  jcs @x
  tay
  lda demt_lo,y
  sta sptr
  lda demt_hi,y
  sta sptr+1
  lda #3
  jsr at_x
  jmp puts
@page:
  lda #WHITE
  sta col
  lda #<t_page
  sta sptr
  lda #>t_page
  sta sptr+1
  lda #1
  jsr at_x
  jsr puts
  lda cury+4
  lsr a
  lsr a
  lsr a
  clc
  adc #1
  jsr puthex
  ldy #1
  jsr skipstr
  jsr puts
  lda #NDEMOS/8+1
  jsr puthex
  ldy #1
  jsr skipstr
  jmp puts
@msg:
  lda #RED
  sta col
  lda #<t_conf
  sta sptr
  lda #>t_conf
  sta sptr+1
  ldy confirm
  jsr skipstr
  lda #1
  jsr at_x
  jmp puts
@info:
  sec
  sbc #18
  cmp #8
  bcs @x
  tay
  lda #WHITE
  sta col
  lda #<t_info
  sta sptr
  lda #>t_info
  sta sptr+1
  jsr skipstr
  lda #1
  jsr at_x
  jmp puts
@x:
  rts

; ------------------------------------------------------------
;  Sprites: cursor, cabezal, leds y botella
; ------------------------------------------------------------
.bank 7
; tmp0 = x, tmp1 = y, tmp2 = tile, tmp3 = paleta
spr:
  ldx oamx
  lda tmp1
  sec
  sbc #1
  sta OAM,x
  lda tmp2
  sta OAM+1,x
  lda tmp3
  sta OAM+2,x
  lda tmp0
  sta OAM+3,x
  inx
  inx
  inx
  inx
  stx oamx
  rts
.bank 0

sprites:
  jsr oam_clear
  lda g_room               ; en un cuarto se confundiria con las que caen
  jpl @tab
  ; botella: salta con cada negra
  lda #247
  sta tmp0
  lda #208                 ; abajo a la derecha
  sta tmp1
  lda play
  beq @still
  lda vis_step
  and #3
  bne @still
  lda #205
  sta tmp1
@still:
  lda #7
  sta tmp2
  lda #2
  sta tmp3
  jsr spr
  lda tmp1
  clc
  adc #8
  sta tmp1
  inc tmp2
  jsr spr
@tab:
  ldx scr
  beq s_seq
  dex
  jeq s_note
  dex
  jeq s_syn
  dex
  jeq s_song
  dex
  jeq s_demo
  dex
  bne @ng
  jsr s_game
  jmp walker
@ng:
  dex
  jeq spr_mix
  dex
  jeq s_roll
  jmp s_live

s_seq:
  lda curx
  asl a
  asl a
  asl a
  clc
  adc #64
  sta tmp0
  ldx cury
  lda lane_y,x
  asl a
  asl a
  asl a
  sta tmp1
  lda #1
  sta tmp2
  sta tmp3
  jsr spr
  lda tmp1
  clc
  adc #8
  sta tmp1
  inc tmp2
  jsr spr
  ; cabezal
  lda play
  beq @leds
  lda vis_pat
  cmp cur_pat
  bne @leds
  lda vis_step
  asl a
  asl a
  asl a
  clc
  adc #64
  sta tmp0
  lda #4
  sta tmp2
  lda #0
  sta tmp3
  lda #26
  sta tmp1
  jsr spr
  lda #158
  sta tmp1
  jsr spr
@leds:
  lda #6
  sta tmp2
  lda #0
  sta tmp3
  lda #48
  sta tmp0
  ldy #10
@l:
  tya
  jsr lane_ix
  tax
  lda led,x
  beq @n
  lda lane_y,y
  asl a
  asl a
  asl a
  sta tmp1
  jsr spr
@n:
  dey
  bpl @l
  rts

s_note:
  ldx #2                   ; una luz junto al nombre de cada columna
  lda #40
  sta tmp1
  lda #6
  sta tmp2
  lda #0
  sta tmp3
@tl:
  lda led+8,x
  beq @tn
  lda led_x,x
  sta tmp0
  txa
  pha
  jsr spr
  pla
  tax
@tn:
  dex
  bpl @tl
  lda curx+1
  jsr div5
  asl a                    ; pista * 9
  asl a
  asl a
  sta tmp0
  txa
  clc
  adc tmp0
  ldy tmp3
  adc fld_x,y
  asl a
  asl a
  asl a
  sta tmp0
  lda cury+1
  asl a
  asl a
  asl a
  clc
  adc #57
  sta tmp1
  ldy #1
  lda tmp3
  bne @one
  ldy #3
@one:
  jsr under
  lda play
  beq @x
  lda vis_pat
  cmp cur_pat
  bne @x
  lda vis_step
  asl a
  asl a
  asl a
  clc
  adc #56
  sta tmp1
  lda #0
  sta tmp0
  sta tmp3
  lda #5
  sta tmp2
  jmp spr
@x:
  rts

; subrayado de Y tiles en tmp0,tmp1
under:
  lda #3
  sta tmp2
  lda #1
  sta tmp3
@l:
  jsr spr
  lda tmp0
  clc
  adc #8
  sta tmp0
  dey
  bne @l
  rts

s_syn:
  lda curx+2
  and #7
  sta tmp0
  asl a
  adc tmp0
  adc #8
  asl a
  asl a
  asl a
  sta tmp0
  lda cury+2
  asl a
  asl a
  asl a
  asl a
  clc
  adc #65
  sta tmp1
  ldy #1
  lda curx+2               ; el preset ocupa dos letras
  cmp #16
  bcc @1
  lda cury+2
  bne @1
  iny
@1:
  jmp under

s_song:
  lda cury+3
  cmp #4
  bcs @ord
  asl a
  asl a
  asl a
  adc #33
  sta tmp1
  lda #64
  sta tmp0
  ldy #3
  jsr under
  jmp @play
@ord:
  asl a
  asl a
  asl a
  clc
  adc #41
  sta tmp1
  lda curx+3
  sta tmp0
  asl a
  adc tmp0
  adc #5
  asl a
  asl a
  asl a
  sta tmp0
  ldy #2
  jsr under
@play:
  lda play
  cmp #2
  bne @x
  lda vis_pos              ; marca verde en la posicion que suena
  and #$78
  clc
  adc #73
  sta tmp1
  lda vis_pos
  and #7
  sta tmp0
  asl a
  adc tmp0
  adc #5
  asl a
  asl a
  asl a
  sta tmp0
  lda #0
  sta tmp3
  lda #3
  sta tmp2
  jsr spr
  lda tmp0
  clc
  adc #8
  sta tmp0
  jmp spr
@x:
  rts

s_demo:
  lda cury+4
  and #7
  asl a
  asl a
  asl a
  clc
  adc #40
  sta tmp1
  lda #12
  sta tmp0
  lda #1
  sta tmp3
  lda #5
  sta tmp2
  jmp spr

.bank 7
; ------------------------------------------------------------
;  NMI: video primero, audio siempre
; ------------------------------------------------------------
SIG = $06FE                ; lugar fijo en todas las versiones
nmi:
  pha
  txa
  pha
  tya
  pha
  lda SIG                  ; un estado guardado con otra version del ROM trae la memoria
  cmp #<BUILD              ; ordenada de otra forma: arrancar de nuevo
  bne @other
  lda SIG+1
  cmp #>BUILD
  beq @same
@other:
  jmp reset
@same:
  lda nmi_ready
  jeq @novid
  lda #0
  sta $2003
  lda #>OAM
  sta $4014
  lda palq
  bmi @nopal
  asl a
  asl a
  asl a
  asl a
  tax
  lda #$3F
  sta $2006
  lda #0
  sta $2006
  ldy #16
@pl:
  lda pal_sets,x
  sta $2007
  inx
  dey
  bne @pl
  lda #$FF
  sta palq
@nopal:
  lda lb_hi
  beq @l2
  sta $2006
  lda lb_lo
  sta $2006
  ldx #0
@c1:
  lda LBUF,x
  sta $2007
  lda LBUF+1,x
  sta $2007
  inx
  inx
  cpx #32
  bne @c1
@l2:
  lda lb_hi+1
  beq @done
  sta $2006
  lda lb_lo+1
  sta $2006
  ldx #0
@c2:
  lda LBUF+32,x
  sta $2007
  lda LBUF+33,x
  sta $2007
  inx
  inx
  cpx #32
  bne @c2
@done:
  lda vq_n
  beq @novu
  ldx #0
  ldy #0
@vu:
  lda vq_hi,y
  sta $2006
  lda vq_lo,y
  sta $2006
  lda VBUF+0,x
  sta $2007
  lda VBUF+1,x
  sta $2007
  lda VBUF+2,x
  sta $2007
  lda VBUF+3,x
  sta $2007
  lda VBUF+4,x
  sta $2007
  lda VBUF+5,x
  sta $2007
  lda VBUF+6,x
  sta $2007
  lda VBUF+7,x
  sta $2007
  lda VBUF+8,x
  sta $2007
  lda VBUF+9,x
  sta $2007
  lda VBUF+10,x
  sta $2007
  lda VBUF+11,x
  sta $2007
  lda VBUF+12,x
  sta $2007
  lda VBUF+13,x
  sta $2007
  lda VBUF+14,x
  sta $2007
  lda VBUF+15,x
  sta $2007
  txa
  clc
  adc #16
  tax
  iny
  cpy vq_n
  jne @vu
@novu:
  lda #0
  sta vq_n
  sta lb_hi
  sta lb_hi+1
  sta $2006
  sta $2006
  ldx scrx
  stx $2005
  sta $2005
  lda #$88
  sta $2000
  lda #$1E
  sta $2001
  lda #0
  sta nmi_ready
@novid:
  inc frame
  jsr audio
  pla
  tay
  pla
  tax
  pla
irq:
  rti

.include "audio.asm"

; pone el banco A en $8000. El NMI no lo toca: todo lo suyo esta en el banco fijo y en la RAM
bank_set:
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  rts
; vuelve al bucle principal con la interfaz a mano
main0:
  lda #0
  jsr bank_set
  jmp main
go_splash:
  lda #2
  jsr bank_set
  jsr !splash
  lda #0
  jmp bank_set

; cuarto cargado: su mapa y sus atributos, directo a la memoria de video apagada
room_vram:
  lda #3
  jsr bank_set
  lda g_room
  sta sptr+1
  asl a
  adc sptr+1
  adc #$80
  sta sptr+1
  lda #0
  sta sptr
  bit $2002
  lda #$20
  sta $2006
  lda #0
  sta $2006
  ldx #6*32                ; las filas de arriba, vacias
@t:
  sta $2007
  dex
  bne @t
  ldx #3
  ldy #0
  jsr @copy                ; 704 = 512 + 192
  ldy #0
@m:
  lda (sptr),y
  sta $2007
  iny
  cpy #192
  bne @m
  lda #0                   ; filas 28 y 29
  ldx #64
@z:
  sta $2007
  dex
  bne @z
@a:
  lda (sptr),y
  sta $2007
  iny
  bne @a
  lda #0
  jmp bank_set
@copy:
  dex
  beq @x
@p:
  lda (sptr),y
  sta $2007
  iny
  bne @p
  inc sptr+1
  bne @copy
@x:
  rts

; la fila A del cuarto en la linea que se esta armando, desde LBUF+X
room_copy:
  sta tmp0
  lda #0
  sta sptr
  lda tmp0                 ; * 32
  lsr a
  ror sptr
  lsr a
  ror sptr
  lsr a
  ror sptr
room_attrs:                ; 32 bytes desde A*256 + sptr
  jsr room_base
  lda #3
  jsr bank_set
  ldy #0
@l:
  lda (sptr),y
  sta LBUF,x
  inx
  iny
  cpy #32
  bne @l
  lda #0
  jmp bank_set
room_base:                 ; sptr+1 = A + principio del cuarto
  sta sptr+1
  lda g_room
  asl a
  adc g_room
  adc sptr+1
  adc #$80
  sta sptr+1
  rts

go_race:
  lda #1
  jsr bank_set
  jmp !race_start
; desde la carrera: Select + izquierda / derecha
far_combo:
  lda #0
  jsr bank_set
  jmp !sel_combo

.include "data.asm"
.bank 0
.include "game.asm"
.include "mixer.asm"
.include "roll.asm"
.include "live.asm"
.include "rooms.asm"
.bank 2
.include "splash.asm"
.bank 1
.include "race.asm"
; Lo que se agrego en la 1.4 va detras de los records: las canciones viejas siguen valiendo
.sram
.org $7910
i_mag:     .res 2          ; "16": s_inst vale
.org $7920
s_inst:    .res 128        ; 16 instrumentos x 8 parametros
s_mix2:    .res 8          ; atenuacion de la segunda pagina de bateria
x_mag:     .res 2          ; "P2": s_mix2 y s_pat2 valen
.org $7A00
s_pat2:    .res 1024       ; 32 patrones x (16 pasos + 16 acentos)
clip2:     .res 32
s_drum:    .res 128        ; 16 sonidos de bateria x 8 parametros (ver tools/drums.py)
d_mag:     .res 2          ; "D1": s_drum vale
.include "../build/gen.asm"

; Arranque del MMC1. Cualquier banco puede aparecer en $C000 al encender: build.py copia
; este final en todos, y el fijo queda puesto antes de saltar
.bank 7
.org $FF80
reset:
  sei
  ldx #$FF
  txs
  stx $8000                ; reinicia el registro de desplazamiento
  lda #%11110              ; $C000 fijo en el ultimo banco, CHR en dos bancos de 4 KB, espejo vertical
  ldx #5
@c:
  sta $8000
  lsr a
  dex
  bne @c
  ldx #5                   ; A = 0: fondo banco 0
@h:
  sta $A000
  dex
  bne @h
  lda #1                   ; sprites banco 1
  ldx #5
@s:
  sta $C000
  lsr a
  dex
  bne @s
  ldx #5                   ; A = 0: PRG banco 0 y RAM habilitada
@p:
  sta $E000
  dex
  bne @p
  jmp !start
.org $FFFA
  .word nmi, reset, irq
