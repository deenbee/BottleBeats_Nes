; ============================================================
;  Bottle Racer: carrera en perspectiva, esquivando botellas
;
;  La pista esta dibujada recta en las dos tablas de nombres. Cada 2 lineas
;  se cambia desplazamiento y tabla (curvas y movimiento), sincronizado con el
;  sprite 0. El MMC1 no tiene interrupciones: el bucle cuenta ciclos exactos.
;  Mientras se corre no se usa el DMC, porque robaria ciclos a ese bucle.
; ============================================================
XS = $0600                 ; desplazamiento de cada tramo (con signo)
NTS = $0640                ; valor de $2000 de cada tramo
R_OBJ = 8                  ; 0-3 botellas, 4-5 arboles, 6-7 rivales
R_CARY = 84                ; y de la pista a la altura del auto
R_FAR = $1F                ; distancia de aparicion (byte alto)
RK_GOLD = 3
RK_TREE = 4
RK_RIVAL = 5               ; 5 auto amarillo, 6 parlante, 7 auto verde

.zeropage
rmode:     .res 1          ; 1 = corriendo (pantalla completa)
palq:      .res 1          ; paleta pendiente, $FF ninguna
palcur:    .res 1
g_mode:    .res 1          ; 0 menu, 1 Bottle Shooter, 3 resultado de la carrera
rfrac:     .res 1
rstep:     .res 1
rprev:     .res 1
rt0:       .res 1
racl:      .res 1
rach:      .res 1
rstl:      .res 1
rsth:      .res 1
rcam:      .res 2          ; posicion en la pista
.bss
r_px:      .res 1          ; posicion lateral con signo, 0 = centro
r_pxf:     .res 1
r_sp:      .res 1          ; velocidad 0-80
r_spf:     .res 1
r_c:       .res 1          ; curva actual con signo, -15..15
r_ct:      .res 1          ; curva a la que se tiende
r_cd:      .res 1          ; largo que le queda al tramo
r_prl:     .res 1          ; |curva| * velocidad / 4
r_prh:     .res 1
r_hillf:   .res 1
r_time:    .res 1
r_fr:      .res 1
r_stage:   .res 1
r_dist:    .res 2          ; hasta el control, en unidades de 256
r_sclo:    .res 1
r_schi:    .res 1
r_dig:     .res 5
r_turbo:   .res 1
r_inv:     .res 1
r_gap:     .res 1
r_tgap:    .res 1
r_side:    .res 1
r_new:     .res 1
r_first:   .res 1
r_rgap:    .res 1
r_beat:    .res 1
r_k:       .res R_OBJ
r_zl:      .res R_OBJ
r_zh:      .res R_OBJ
r_y:       .res R_OBJ
r_lane:    .res R_OBJ
r_done:    .res R_OBJ
.sram
r_bmag:    .res 2
r_best:    .res 2
.code

.bank 0
; ------------------------------------------------------------
; Menu de juegos y resultado (pantallas de texto)
u_gmenu:
  lda new
  and #B_U+B_D
  beq @1
  ldx cury+5
  and #B_D
  beq @up
  inx
  cpx #3
  bcc @s
  ldx #0
  beq @s
@up:
  dex
  bpl @s
  ldx #2
@s:
  stx cury+5
@1:
  lda new
  bpl @x
  ldx cury+5
  dex
  jeq go_race
  bmi @shoot
  lda #4
  sta g_mode
  jmp all_dirty
@shoot:
  lda #1
  sta g_mode
  jmp g_reset
@x:
  rts

u_result:
  lda g_cool
  beq @1
  dec g_cool
  rts
@1:
  lda new
  jmi go_race
to_menu:
  lda new
  and #B_B
  beq @x
  lda #0
  sta g_mode
  sta scrx
  jmp all_dirty
@x:
  rts

.bank 1
race_start:
  ldx #r_done+R_OBJ-1-r_px
  lda #0
@c:
  sta r_px,x
  dex
  bpl @c
  sta rcam
  sta rcam+1
  sta scrx
  sta g_trig
  sta r_dig
  lda #1
  sta r_stage
  sta r_first
  lda #50
  sta r_time
  sta r_fr
  lda #6
  sta r_cd                 ; empieza en recta
  sta r_gap
  lda #2
  sta r_tgap
  sta r_rgap
  jsr race_dist
  jsr race_digits
  lda play
  bne @on
  jsr toggle_play
@on:
  ; sin DMC durante la carrera
  lda #1
  sta rmode
  lda #$0F
  sta $4015
  lda #1
  sta palcur
  ; --- cargar la pantalla con el video apagado (el audio sigue en el NMI)
  lda #0
  sta $2001
  lda #2
  jsr chr_set
  ldx #0
  ldy #>race_pal
  lda #<race_pal
  jsr load_pal
  bit $2002
  lda #$20
  sta $2006
  lda #$00
  sta $2006
  lda #<r_roada
  ldy #>r_roada
  jsr race_nt
  lda #<r_roadb
  ldy #>r_roadb
  jsr race_nt
  rts

race_dist:
  lda #<480
  sta r_dist
  lda #>480
  sta r_dist+1
  rts

; una tabla de nombres: cielo + pista (A/Y) + atributos
race_nt:
  pha
  tya
  pha
  lda #<r_sky
  sta sptr
  lda #>r_sky
  sta sptr+1
  ldx #2
  ldy #0
  jsr @copy
  pla
  sta sptr+1
  pla
  sta sptr
  ldx #1
  jsr @copy
  ldy #0
@r:
  lda (sptr),y             ; 448 = 256 + 192
  sta $2007
  iny
  cpy #192
  bne @r
  ldx #64
@a:
  lda #0                   ; filas 0-15 paleta 0, el resto paleta 1
  cpx #33
  bcs @a0
  lda #$55
@a0:
  sta $2007
  dex
  bne @a
  rts
@copy:
  ldy #0
@p:
  lda (sptr),y
  sta $2007
  iny
  bne @p
  inc sptr+1
  dex
  bne @p
  rts

.bank 7
; 32 colores desde A/Y, con el video apagado
load_pal:
  sta sptr
  sty sptr+1
  bit $2002
  lda #$3F
  sta $2006
  lda #$00
  sta $2006
  tay
@l:
  lda (sptr),y
  sta $2007
  iny
  cpy #32
  bne @l
  rts

chr_bg:                    ; solo el fondo
  ldx #5
@a:
  sta $A000
  lsr a
  dex
  bne @a
  rts
; bancos CHR A (fondo) y A+1 (sprites). El NMI no toca el mapper
chr_set:
  pha
  jsr chr_bg
  pla
  clc
  adc #1
  ldx #5
@b:
  sta $C000
  lsr a
  dex
  bne @b
  rts

.bank 1
; vuelve a la pantalla de texto
race_quit:
  lda nmi_ready            ; el cuadro anterior tiene que haber salido
  bne race_quit
  lda #0
  sta rmode
  sta $2001
  sta scrx
  sta palcur
  jsr chr_set
  lda #<palette
  ldy #>palette
  jsr load_pal
  bit $2002
  lda #$20
  sta $2006
  lda #0
  sta $2006
  tax
  ldy #8
@c:
  sta $2007
  inx
  bne @c
  dey
  bne @c
  jmp all_dirty

; ------------------------------------------------------------
; Un cuadro de carrera (reemplaza al bucle normal)
; Dibuja lo calculado, divide la pantalla y despues calcula el cuadro siguiente:
; asi se aprovechan las lineas que sobran al final. El NMI puede llegar en medio.
race_frame:
  jsr race_sprites
  jsr race_tables
  lda r_first              ; el primer cuadro el video todavia esta apagado
  bne @skip
  jsr raster
@skip:
  lda #0
  sta r_first
  lda #1
  sta nmi_ready
  jsr read_pad
  lda new
  and #B_ST
  beq @nst
  lda pad
  and #B_SEL
  bne @nst
  jsr toggle_play
@nst:
  lda pad
  and #B_SEL
  beq @run
  lda new
  and #B_L+B_R
  beq @run
  lda #0                   ; Select + izquierda/derecha: salir a otra pestana
  sta g_mode
  jsr race_quit
  jsr far_combo
  jmp race_hide
@run:
  jsr race_logic
  lda rmode
  beq race_hide            ; se acabo el tiempo
  jmp main
race_hide:
  jsr oam_clear
  lda #1
  sta nmi_ready
  jmp main0

.bank 7
oam_clear:
  ldx #0
  stx oamx
  lda #$F0
@h:
  sta OAM,x
  inx
  inx
  inx
  inx
  bne @h
  rts

.bank 1
; ------------------------------------------------------------
; Division de pantalla. Cada vuelta dura exactamente 2 lineas:
; 227.33 ciclos en NTSC y clones de 50 Hz, 213.125 en PAL
raster:
  lda #0
  sta rfrac
  sta rprev
  ldy #0
@w:
  bit $2002                ; sprite 0, o el vblank si algo salio mal
  bvs @hit
  bpl @w
  rts
@hit:
  lda region
  cmp #1
  beq @p
  lda #85
  sta rstep
  ldx #R_D0N
@d:
  dex
  bne @d
  jmp raster_n
@p:
  lda #32
  sta rstep
  ldx #R_D0P
@e:
  dex
  bne @e
  jmp raster_p
R_D0N = 10
R_D0P = 8

.align 128
raster_n:
@l:
  lda XS,y                 ; 1) con la linea ya copiada: tabla y desplazamiento grueso
  and #$F8                 ;    nuevos, desplazamiento fino todavia viejo
  sta rt0
  lda rprev
  and #7
  ora rt0
  ldx NTS,y
  sta $2005
  stx $2000
  sta $2005
  ldx #11
@a:
  dex
  bne @a
  nop
  nop
  nop
  lda XS,y                 ; 2) en el hblank: desplazamiento fino nuevo
  sta rprev
@hb:
  sta $2005
  sta $2005
  lda rfrac
  clc
  adc rstep
  sta rfrac
  bcs @c
@c:
  ldx #18
@b:
  dex
  bne @b
  nop
  nop
  nop
  iny
  cpy #R_N
  bne @l
  rts
.align 128
raster_p:
@l:
  lda XS,y
  and #$F8
  sta rt0
  lda rprev
  and #7
  ora rt0
  ldx NTS,y
  sta $2005
  stx $2000
  sta $2005
  ldx #10
@a:
  dex
  bne @a
  nop
  nop
  lda XS,y
  sta rprev
@hb:
  sta $2005
  sta $2005
  lda rfrac
  clc
  adc rstep
  sta rfrac
  bcs @c
@c:
  ldx #17
@b:
  dex
  bne @b
  nop
  nop
  iny
  cpy #R_N
  bne @l
  rts

; ------------------------------------------------------------
; Tablas del cuadro: XS = camara lateral - curva; NTS = franja segun la profundidad
race_tables:
  lda r_px                 ; pendiente por tramo = px * 1.25 / 256
  cmp #$80
  ror a
  cmp #$80
  ror a
  clc
  adc r_px
  sta rstl
  ldx #0
  cmp #$80
  bcc @s
  dex
@s:
  stx rsth
  lda #0
  sta racl
  sta rach
  lda r_c
  bpl @cp
  eor #$FF
  clc
  adc #1
@cp:
  tax
  lda r_cur_lo,x
  sta sptr
  lda r_cur_hi,x
  sta sptr+1
  ldy #0
  lda r_c
  bmi @left
@r:
  lda racl
  clc
  adc rstl
  sta racl
  lda rach
  adc rsth
  sta rach
  sec
  sbc (sptr),y
  sta XS,y
  lda r_ztab,y
  clc
  adc rcam
  eor XS,y
  asl a
  lda #$44
  rol a
  sta NTS,y
  iny
  cpy #R_N
  bne @r
  rts
@left:
  lda racl
  clc
  adc rstl
  sta racl
  lda rach
  adc rsth
  sta rach
  clc
  adc (sptr),y
  sta XS,y
  lda r_ztab,y
  clc
  adc rcam
  eor XS,y
  asl a
  lda #$44
  rol a
  sta NTS,y
  iny
  cpy #R_N
  bne @left
  rts

; ------------------------------------------------------------
race_logic:
  ; --- reloj
  dec r_fr
  bne @tok
  lda #60                  ; siempre 60 cuadros: a 50 Hz todo va igual de lento, auto y reloj
  sta r_fr
  dec r_time
  bne @tok
  jmp race_end
@tok:
  lda r_inv
  beq @ni
  dec r_inv
@ni:
  ; --- velocidad
  ldx #63                  ; maxima
  lda r_turbo
  beq @nt
  dec r_turbo
  ldx #80
  lda r_spf
  clc
  adc #160
  sta r_spf
  bcc @nt
  inc r_sp
@nt:
  stx tmp0
  lda r_px                 ; fuera de la pista
  bpl @ab
  eor #$FF
  clc
  adc #1
@ab:
  cmp #68
  bcc @onr
  lda r_sp
  cmp #28
  bcc @onr
  dec r_sp
@onr:
  lda pad
  and #B_B
  bne @brake
  lda pad
  bmi @gas
  lda #40
  bne @slow
@brake:
  lda #220
@slow:
  sta tmp1
  lda r_spf
  sec
  sbc tmp1
  sta r_spf
  lda r_sp
  sbc #0
  bcs @sv
  lda #0
  sta r_spf
@sv:
  sta r_sp
  jmp @cap
@gas:
  lda r_spf
  clc
  adc #52
  sta r_spf
  bcc @cap
  inc r_sp
@cap:
  lda r_sp
  cmp tmp0
  bcc @spok
  beq @spok
  dec r_sp
@spok:
  ; --- avanzar
  lda rcam
  clc
  adc r_sp
  sta rcam
  bcc @nwrap
  inc rcam+1
  jsr race_unit
@nwrap:
  ; --- fuerza de la curva = |c| * velocidad / 4
  lda #0
  sta r_prh
  ldx r_c
  beq @pz
  bpl @pp
  txa
  eor #$FF
  tax
  inx
@pp:
  clc
  adc r_sp
  bcc @p1
  inc r_prh
  clc
@p1:
  dex
  bne @pp
@pz:
  lsr r_prh
  ror a
  lsr r_prh
  ror a
  sta r_prl
  lda r_c
  bmi @cl
  ; curva a la derecha: empuja a la izquierda, el horizonte corre
  lda r_pxf
  sec
  sbc r_prl
  sta r_pxf
  lda r_px
  sbc r_prh
  sta r_px
  lda r_hillf
  clc
  adc r_prl
  sta r_hillf
  lda scrx
  adc r_prh
  sta scrx
  jmp @steer
@cl:
  lda r_pxf
  clc
  adc r_prl
  sta r_pxf
  lda r_px
  adc r_prh
  sta r_px
  lda r_hillf
  sec
  sbc r_prl
  sta r_hillf
  lda scrx
  sbc r_prh
  sta scrx
@steer:
  ldx #0
  lda r_sp
  beq @st0
  inx
  cmp #20
  bcc @st0
  inx
@st0:
  stx tmp1
  lda pad
  and #B_R
  beq @nr
  lda r_px
  clc
  adc tmp1
  sta r_px
@nr:
  lda pad
  and #B_L
  beq @nl
  lda r_px
  sec
  sbc tmp1
  sta r_px
@nl:
  lda r_px                 ; limites -88..88
  bmi @neg
  cmp #89
  bcc @lim
  lda #88
  bne @sl
@neg:
  cmp #168
  bcs @lim
  lda #168
@sl:
  sta r_px
@lim:

  ; --- objetos
  ldx #R_OBJ-1
@o:
  lda r_k,x
  jeq @on
  cmp #RK_RIVAL
  bcc @still
  tay                      ; los rivales tambien avanzan
  lda r_zl,x
  clc
  adc r_rsp-RK_RIVAL,y
  sta r_zl,x
  bcc @still
  inc r_zh,x
@still:
  lda r_zl,x
  sec
  sbc rcam
  sta tmp1
  lda r_zh,x
  sbc rcam+1
  cmp #$20
  bcs @far
  cmp #8
  bcs @mid
  asl a                    ; cerca: distancia / 8
  asl a
  asl a
  asl a
  asl a
  sta tmp2
  lda tmp1
  lsr a
  lsr a
  lsr a
  ora tmp2
  tay
  lda r_near,y
  jmp @y
@mid:
  asl a                    ; lejos: distancia / 32
  asl a
  asl a
  sta tmp2
  lda tmp1
  lsr a
  lsr a
  lsr a
  lsr a
  lsr a
  ora tmp2
  tay
  lda r_far-64,y
  jmp @y
@far:
  cmp #$F0                 ; ya paso
  bcs @gone
  cmp #$28                 ; un rival que se escapo
  bcs @lost
  lda #254                 ; todavia no se ve
  bne @y
@lost:
  lda #0
  sta r_k,x
  beq @on
@gone:
  lda #255
@y:
  sta r_y,x
  cmp #254
  beq @on
  cmp #R_CARY
  bcs @near
  cmp #72                  ; se volvio a adelantar: puede chocar de nuevo
  bcs @on
  lda #0
  sta r_done,x
  beq @on
@near:
  lda r_done,x
  bne @passed
  inc r_done,x
  jsr race_touch
@passed:
  lda r_y,x
  cmp #104
  bcc @on
  lda #0
  sta r_k,x
@on:
  dex
  jpl @o

  ; --- aparicion de botellas, con un sonido de la cancion si esta sonando
  lda r_gap
  bne @nog
  lda play
  beq @sp
  lda g_trig
  beq @nog
@sp:
  jsr race_spawn
@nog:
  lda #0
  sta g_trig
  rts

; El objeto X llego a la altura del auto
race_touch:
  lda r_k,x
  cmp #RK_TREE
  beq @x
  ldy r_lane,x
  lda r_lanecar,y
  sec
  sbc r_px
  bpl @a
  eor #$FF
  clc
  adc #1
@a:
  sta tmp0
  ldy #18                  ; ancho del choque
  lda r_k,x
  cmp #RK_RIVAL
  bcc @w
  ldy #22
@w:
  sty tmp1
  lda tmp0
  cmp tmp1
  bcs @miss
  lda r_k,x
  cmp #RK_GOLD
  beq @gold
  lda r_inv
  bne @x
  lda r_k,x
  cmp #RK_RIVAL
  bcc @bottle
  lda #20                  ; choque con un rival: sigue su camino y tu quedas atras
  cmp r_sp
  bcs @hit
  sta r_sp
  bcc @hit
@bottle:
  lda #0                   ; choque: se rompe la botella y se pierde velocidad
  sta r_k,x
  sta r_turbo
  lda r_sp
  lsr a
  lsr a
  sta r_sp
@hit:
  lda #0
  sta r_turbo
  lda #70
  sta r_inv
  lda #1
  sta pv_req
@x:
  rts
@gold:
  lda #0
  sta r_k,x
  lda #150
  sta r_turbo
  lda #6
  sta pv_req
  lda #10
  jmp race_score
@miss:
  lda r_k,x
  cmp #RK_GOLD
  beq @x
  cmp #RK_RIVAL
  lda #1                   ; esquivada
  bcc race_score
  lda #5                   ; rival adelantado
race_score:
  clc
  adc r_sclo
  sta r_sclo
  bcc race_digits
  inc r_schi
; digitos del puntaje (solo cuando cambia; conserva X)
race_digits:
  lda r_sclo
  sta tmp1
  lda r_schi
  sta tmp2
  ldy #4
@d:
  lda #0
  sta r_dig,y
@s:
  lda tmp1
  sec
  sbc ten_lo,y
  sta tmp0
  lda tmp2
  sbc ten_hi,y
  bcc @n
  sta tmp2
  lda tmp0
  sta tmp1
  lda r_dig,y
  adc #0                   ; C = 1
  sta r_dig,y
  bne @s
@n:
  dey
  bpl @d
  rts

; Cada 256 unidades de pista
race_unit:
  lda r_gap
  beq @g
  dec r_gap
@g:
  dec r_rgap
  bne @nr
  jsr race_rival
@nr:
  dec r_tgap
  bne @tr
  lda #4
  sta r_tgap
  lda r_side
  eor #1
  sta r_side
  clc
  adc #4
  tax
  lda r_k,x
  bne @tr
  lda #RK_TREE
  sta r_k,x
  lda r_side
  clc
  adc #5
  jsr race_put
@tr:
  ; la curva se acerca de a uno a su valor
  lda r_c
  cmp r_ct
  beq @seg
  sec
  sbc r_ct
  bmi @up
  dec r_c
  jmp @seg
@up:
  inc r_c
@seg:
  dec r_cd
  bne @dist
  jsr random
  jsr random
  lda rng
  and #15
  clc
  adc #14                  ; largo 14-29
  sta r_cd
  lda r_stage              ; curvas mas cerradas en cada etapa: 6, 8, 10... 15
  asl a
  clc
  adc #4
  cmp #15
  bcc @mx
  lda #15
@mx:
  sta tmp0
  jsr random
  jsr random
  lda rng
  and #15
  cmp tmp0
  bcc @ok
  lda #0                   ; las que se pasan son rectas
@ok:
  bit rng
  bvc @pos
  eor #$FF
  clc
  adc #1
@pos:
  sta r_ct
@dist:
  lda r_dist
  bne @d1
  dec r_dist+1
@d1:
  dec r_dist
  lda r_dist
  ora r_dist+1
  beq @check
  and #0
  lda r_dist
  and #7                   ; 10 puntos cada tanto por avanzar
  bne @x
  lda #1
  jmp race_score
@x:
  rts
@check:
  ; punto de control: tiempo extra, nuevo paisaje
  inc r_stage
  jsr race_dist
  lda r_stage
  cmp #8
  bcc @tb
  lda #8
@tb:
  tay
  lda r_bonus-2,y
  clc
  adc r_time
  cmp #99
  bcc @t
  lda #99
@t:
  sta r_time
  lda r_stage
@m3:
  cmp #4
  bcc @pl
  sbc #3
  bne @m3
@pl:
  sta palcur
  sta palq
  lda #4
  sta pv_req
  lda #50
  jmp race_score

; un rival nuevo, si hay lugar
race_rival:
  lda #12
  sta r_rgap
  ldx #6
  lda r_k,x
  beq @put
  inx
  lda r_k,x
  bne @x
@put:
  jsr random
  jsr random
  lda rng
  and #3
  tay
  lda r_rkind,y
  sta r_k,x
  jsr random
  lda rng
  eor frame
  and #7
  tay
  lda r_lanes,y
  jmp race_put
@x:
  rts

race_spawn:
  ldx #3
@f:
  lda r_k,x
  beq @put
  dex
  bpl @f
  rts
@put:
  jsr random
  jsr random
  lda rng
  and #15
  tay
  lda r_kinds,y
  sta r_k,x
  jsr random
  jsr random
  lda rng
  eor frame
  and #7
  tay
  lda r_lanes,y
  jsr race_put
  ldy r_stage
  cpy #8
  bcc @g
  ldy #8
@g:
  lda r_gaps-1,y
  sta r_gap
  rts

; coloca el objeto X en el carril A, al fondo
race_put:
  sta r_lane,x
  lda #0
  sta r_done,x
  lda #254
  sta r_y,x
  lda rcam
  sta r_zl,x
  lda rcam+1
  clc
  adc #R_FAR
  sta r_zh,x
  rts

; fin: vuelve al texto con el resultado
race_end:
  lda #3
  sta g_mode
  lda #40
  sta g_cool
  jsr race_best
  lda r_best
  cmp r_sclo
  lda r_best+1
  sbc r_schi
  bcs @x
  lda r_sclo
  sta r_best
  lda r_schi
  sta r_best+1
  lda #1
  sta r_new
@x:
  jmp race_quit

.bank 7
; inicializa el record la primera vez
race_best:
  lda r_bmag
  cmp #'R'
  bne @n
  lda r_bmag+1
  cmp #'C'
  beq @x
@n:
  lda #'R'
  sta r_bmag
  lda #'C'
  sta r_bmag+1
  lda #0
  sta r_best
  sta r_best+1
@x:
  rts

.bank 1
; ------------------------------------------------------------
race_sprites:
  ldx #0                   ; golpe del parlante: el primer paso de cada negra
  lda play
  beq @nb
  lda vis_step
  and #3
  bne @nb
  ldx #4
@nb:
  stx r_beat
  lda #0                   ; el resto de la lista se limpia al final
  sta oamx
  ; sprite 0: un punto escondido detras de la montana, en la linea 125
  lda #118
  sta tmp1
  lda #100
  sta tmp0
  lda #13
  sta tmp2
  lda #$20
  sta tmp3
  jsr spr
  ; --- tablero: tiempo, etapa, velocidad, puntaje
  lda #0
  sta tmp3
  lda #16
  sta tmp1
  lda #24
  sta tmp0
  lda #11
  sta tmp2
  jsr spr_adv
  lda r_time
  jsr two_digits
  lda #96
  sta tmp0
  lda r_stage              ; entran 8 sprites por linea: desde la 10, sin bandera
  cmp #10
  bcs @s2
  lda #12
  sta tmp2
  jsr spr_adv
  lda r_stage
  jsr digit
  jmp @sp
@s2:
  jsr two_digits
@sp:
  lda #200
  sta tmp0
  lda r_sp                 ; km/h = velocidad x 3
  asl a
  adc r_sp
  ldy #0
@h:
  cmp #100
  bcc @h1
  sbc #100
  iny
  bne @h
@h1:
  pha
  tya
  jsr digit
  pla
  jsr two_digits
  lda #28
  sta tmp1
  lda #184
  sta tmp0
  ldy #4
@sc:
  lda r_dig,y
  jsr digit
  dey
  bpl @sc
  lda #0
  jsr digit
  ; --- auto (4 x 3, la mitad derecha espejada)
  lda r_inv
  and #4
  beq @car
  jmp @objs
@car:
  lda r_px                 ; centro = 128 + px - XS
  clc
  adc #112
  sec
  sbc XS+R_CARY/2
  sta tmp0
  sta rt0
  lda #194
  sta tmp1
  lda #R_CAR
  sta tmp2
  ldy #3
@cr:
  lda #0
  sta tmp3
  jsr spr_adv
  inc tmp2
  jsr spr_adv
  lda #$40
  sta tmp3
  jsr spr_adv
  dec tmp2
  jsr spr_adv
  inc tmp2
  inc tmp2
  lda rt0
  sta tmp0
  lda tmp1
  clc
  adc #8
  sta tmp1
  dey
  bne @cr
@objs:
  ldx #R_OBJ-1
@o:
  stx rstl
  lda r_k,x
  beq @on
  lda r_y,x
  cmp #104
  bcs @on
  jsr draw_obj
@on:
  ldx rstl
  dex
  bpl @o
  ldx oamx                 ; nunca llega a 64 sprites
  lda #$F0
@cl:
  sta OAM,x
  inx
  inx
  inx
  inx
  bne @cl
  rts

spr_adv:
  jsr spr
  lda tmp0
  clc
  adc #8
  sta tmp0
  rts
two_digits:
  ldy #0
@t:
  cmp #10
  bcc @u
  sbc #10
  iny
  bne @t
@u:
  pha
  tya
  jsr digit
  pla
digit:
  clc
  adc #1
  sta tmp2
  jmp spr_adv

; objeto X con su base en la linea A de la pista
draw_obj:
  ldy oamx
  cpy #216
  bcc @room
  rts
@room:
  sta rsth
  ldy #0                   ; tamano segun la distancia
@sz:
  cmp r_szy,y
  bcc @szok
  iny
  bne @sz
@szok:
  sty rach
  tay
  lda r_k,x                ; clase de dibujo + tamano
  tax
  lda r_kcls-1,x
  cpx #6
  bne @ns
  clc
  adc r_beat
@ns:
  clc
  adc rach
  sta rach
  tya
  ldx rstl
  ; centro = 128 + carril(tramo) - XS(tramo), en 16 bits
  lsr a
  sta rt0
  ldy r_lane,x
  lda r_lan_lo,y
  sta sptr
  lda r_lan_hi,y
  sta sptr+1
  ldy rt0
  lda (sptr),y
  ldx #0
  cmp #$80
  bcc @p1
  dex
@p1:
  clc
  adc #128
  sta tmp0
  txa
  adc #0
  sta tmp3
  ldx #0
  lda XS,y
  bpl @p2
  dex
@p2:
  stx racl
  lda tmp0
  sec
  sbc XS,y
  sta tmp0
  lda tmp3
  sbc racl
  bne @x                   ; fuera de la pantalla
  lda tmp0
  cmp #12
  bcc @x
  cmp #244
  bcs @x
  ldy rach
  sec
  sbc r_szc,y              ; mitad del ancho
  sta tmp0
  sta rt0
  lda rsth
  clc
  adc #127
  sec
  sbc r_szh,y
  sta tmp1
  ldx rstl
  lda r_k,x
  tax
  lda r_opal-1,x
  sta tmp3
  lda r_objb,y
  sta tmp2
  ldx r_szr,y
  stx racl
@row:
  ldy rach
  lda r_szw,y
  tay
  ldx oamx
@cl:
  lda tmp1
  sta OAM,x
  lda tmp2
  sta OAM+1,x
  inc tmp2
  lda tmp3
  sta OAM+2,x
  lda tmp0
  sta OAM+3,x
  clc
  adc #8
  sta tmp0
  inx
  inx
  inx
  inx
  dey
  bne @cl
  stx oamx
  lda rt0
  sta tmp0
  lda tmp1
  clc
  adc #8
  sta tmp1
  dec racl
  bne @row
@x:
  rts

.bank 0
; ------------------------------------------------------------
; Texto del menu y del resultado
b_gmenu:
  lda #<t_gmenu
  sta sptr
  lda #>t_gmenu
  sta sptr+1
  ldx #0
  beq rows_text
b_about:
  lda #<t_about
  sta sptr
  lda #>t_about
  sta sptr+1
  ldx #ab_row-gm_row
; textos en la columna 5: X = pares (fila, color) terminados en 0, sptr = textos
rows_text:
  ldy #0
@f:
  lda gm_row,x
  beq @x
  cmp dscan
  beq @t
  inx
  inx
  iny
  bne @f
@t:
  lda gm_row+1,x
  sta col
  jsr skipstr
  lda #5
  jsr at_x
  jmp puts
@x:
  rts

b_result:
  lda #<t_result
  sta sptr
  lda #>t_result
  sta sptr+1
  lda dscan
  cmp #8
  beq @over
  cmp #11
  beq @score
  cmp #13
  beq @best
  cmp #15
  beq @stage
  cmp #18
  beq @rec
@x:
  rts
@over:
  lda #RED
  sta col
  lda #11
  jsr at_x
  jmp puts
@score:
  ldy #1
  jsr @lab
  lda r_sclo
  sta tmp1
  lda r_schi
  sta tmp2
  jmp putscore
@best:
  ldy #2
  jsr @lab
  lda r_best
  sta tmp1
  lda r_best+1
  sta tmp2
  jmp putscore
@stage:
  ldy #3
  jsr @lab
  lda r_stage
  jmp putdec
@rec:
  lda r_new
  beq @x
  lda #RED
  sta col
  ldy #4
  jsr skipstr
  lda #10
  jsr at_x
  jmp puts
@lab:
  jsr skipstr
  lda #8
  jsr at_x
  jmp puts

s_gmenu:
  lda cury+5
  asl a
  asl a
  asl a
  asl a
  asl a
  clc
  adc #80
  sta tmp1
  lda #24
  sta tmp0
  lda #1
  sta tmp3
  lda #5
  sta tmp2
  jmp spr

.bank 1
; ------------------------------------------------------------
race_pal:                  ; el primer escenario y los sprites
  .byte $1A,$21,$1C,$30, $1A,$00,$30,$16, $1A,$00,$30,$16, $1A,$00,$30,$16
  .byte $1A,$0F,$16,$30, $1A,$17,$28,$30, $1A,$0A,$2A,$30, $1A,$05,$16,$30
.bank 7
pal_sets:                  ; 0 texto, 1 dia, 2 atardecer, 3 noche
  .byte $0F,$0C,$16,$30, $0F,$0C,$2A,$30, $0F,$0C,$28,$30, $0F,$0C,$21,$30
  .byte $1A,$21,$1C,$30, $1A,$00,$30,$16, $1A,$00,$30,$16, $1A,$00,$30,$16
  .byte $17,$27,$06,$37, $17,$00,$30,$16, $17,$00,$30,$16, $17,$00,$30,$16
  .byte $0B,$02,$0F,$31, $0B,$00,$30,$16, $0B,$00,$30,$16, $0B,$00,$30,$16
.include "../build/rooms_pal.asm"          ; 4 en adelante: un cuarto de Bottle Shooter cada una
r_bonus:   .byte 42, 40, 38, 37, 36, 35, 34
r_gaps:    .byte 7, 6, 5, 5, 4, 4, 3, 3
r_kinds:   .byte 1,2,1,2,1,2,1,2,1,2,1,2,1,2,3,3
r_lanes:   .byte 0,1,2,3,4,1,2,3
r_lanecar: .byte $D2, $E9, 0, 23, 46, 0, 0       ; posicion lateral de cada carril junto al auto
r_opal:    .byte 2, 3, 1, 2, 1, 0, 2
r_kcls:    .byte 0, 0, 0, 4, 8, 12, 8
r_rsp:     .byte 44, 36, 40           ; el auto va a 63
r_rkind:   .byte 5, 6, 7, 6
r_szy:     .byte 14, 34, 62, 255
.bank 0
gm_row:    .byte 7,WHITE, 10,RED, 11,WHITE, 14,RED, 15,WHITE, 18,RED, 19,WHITE, 0
ab_row:    .byte 6,RED, 7,WHITE, 9,WHITE, 10,WHITE, 14,RED, 15,WHITE, 16,WHITE, 20,RED, 21,WHITE, 22,WHITE, 0
t_gmenu:   .byte "CHOOSE A GAME",0,"BOTTLE SHOOTER",0,"SHOOT TO THE BEAT",0
           .byte "BOTTLE RACER",0,"DODGE THE BOTTLES",0,"ABOUT",0,"CREDITS, DONATE AND GITHUB",0
t_about:   .byte "BOTTLE BEATS",0,"NES EDITION 1.5",0,"DANUBIO RODRIGUEZ",0,"2026",0
           .byte "DONATE",0,"PAYPAL.COM/PAYPALME/",0,"DNBSTARTREK",0,"GITHUB",0,"GITHUB.COM/DEENBEE/",0,"BOTTLEBEATS_NES",0
t_result:  .byte "TIME UP",0,"SCORE  ",0,"BEST   ",0,"STAGE  ",0,"NEW RECORD!",0
