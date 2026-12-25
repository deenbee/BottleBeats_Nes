; ============================================================
;  Pestana GAME: las botellas caen al ritmo de la cancion
;  (adaptado de src/game.py de Bottle Beats mini)
; ============================================================
NB = 8                     ; botellas en pantalla
NS = 9                     ; disparos
NP = 8                     ; chispas
K_POTION = 3               ; tipos: 1 clasica 2 vino 3 pocion 4 hielo 5 jarra 6 oro 7 bomba
K_ICE = 4
K_BOMB = 7
FIELD_TOP = 48
FLOOR = 200                ; y de una botella apoyada en el piso
MAXLEVEL = 10

.zeropage
scrx:      .res 1          ; temblor de pantalla
g_trig:    .res 1          ; sonidos disparados (lo suma el motor de audio)
g_tmp:     .res 1
.bss
g_on:      .res 1
g_cool:    .res 1
g_vars:
g_over:    .res 1
g_combo:   .res 1
g_sclo:    .res 1          ; puntaje / 10
g_schi:    .res 1
g_triple:  .res 1          ; en unidades de 2 cuadros
g_slow:    .res 1
g_slowc:   .res 1
g_shake:   .res 1
g_rot:     .res 1
g_new:     .res 1          ; record nuevo
b_k:       .res 8
s_y:       .res 9
p_t:       .res 8
g_varsend:
g_lives:   .res 1
g_level:   .res 1
g_mult:    .res 1
g_thlo:    .res 1          ; puntaje para el proximo nivel
g_thhi:    .res 1
g_x:       .res 1
g_lstep:   .res 1
b_x:       .res 8
b_yl:      .res 8
b_yh:      .res 8
b_hp:      .res 8
b_fl:      .res 8
s_x:       .res 9
s_dx:      .res 9
p_x:       .res 8
p_y:       .res 8
p_vx:      .res 8
p_vy:      .res 8
.sram
.org $7900                 ; fuera de la cancion: cargar una demo no borra el record
g_bmag:    .res 2
g_best:    .res 2
.code

g_reset:
  lda #0
  ldx #g_varsend-g_vars-1
@c:
  sta g_vars,x
  dex
  bpl @c
  sta g_cool
  sta g_trig
  sta scrx
  lda #1
  sta g_on
  sta g_level
  sta g_mult
  lda #3
  sta g_lives
  lda #40                  ; nivel 2 a los 400 puntos
  sta g_thlo
  lda #0
  sta g_thhi
  lda #116
  sta g_x
  lda vis_step
  sta g_lstep
  lda g_bmag
  cmp #'G'
  bne @nb
  lda g_bmag+1
  cmp #'B'
  beq @ok
@nb:
  lda #0
  sta g_best
  sta g_best+1
  lda #'G'
  sta g_bmag
  lda #'B'
  sta g_bmag+1
@ok:
  jmp all_dirty

hud_dirty:
  lda #1
  sta dirty+4
  sta dirty+5
  rts

; ------------------------------------------------------------
; Un cuadro del juego
u_game:
  lda g_on
  bne @1
  jmp g_reset
@1:
  lda g_over
  beq @play
  lda #0
  sta scrx
  jsr particles
  lda g_cool               ; pausa corta para no reiniciar sin querer
  beq @r
  dec g_cool
  rts
@r:
  lda new
  bpl @x
  jmp g_reset
@x:
  rts
@play:
  inc g_rot
  ; --- temblor
  ldx #0
  lda g_shake
  beq @sh
  dec g_shake
  and #1
  asl a
  tax
@sh:
  stx scrx
  ; --- canon
  lda pad
  and #B_R
  beq @nr
  lda g_x
  cmp #217
  bcs @nr
  adc #3
  sta g_x
@nr:
  lda pad
  and #B_L
  beq @nl
  lda g_x
  cmp #17
  bcc @nl
  sbc #3
  sta g_x
@nl:
  ; --- duracion de los poderes
  lda g_rot
  and #1
  bne @tm
  lda g_triple
  beq @t1
  dec g_triple
@t1:
  lda g_slow
  beq @tm
  dec g_slow
@tm:
  lda g_cool
  beq @t2
  dec g_cool
@t2:
  jsr spawn
  ; --- disparo: al pulsar A, o en cada corchea si se mantiene
  lda new
  bpl @hold
  lda g_cool
  bne @hold
  jsr fire
@hold:
  lda vis_step
  cmp g_lstep
  beq @nofire
  sta g_lstep
  lsr a
  bcs @nofire
  lda play
  beq @nofire
  lda pad
  bpl @nofire
  lda g_cool
  bne @nofire
  jsr fire
@nofire:
  jsr shots
  jsr bottles
; las chispas siguen aunque el juego haya terminado
particles:
  ldx #NP-1
@l:
  lda p_t,x
  beq @n
  dec p_t,x
  lda p_x,x
  clc
  adc p_vx,x
  sta p_x,x
  lda p_y,x
  clc
  adc p_vy,x
  sta p_y,x
  lda p_t,x
  and #3
  bne @n
  inc p_vy,x               ; gravedad
@n:
  dex
  bpl @l
  rts

; ------------------------------------------------------------
; Cada paso con sonidos puede soltar una botella
spawn:
  lda g_trig
  beq @x
  ldy #0
  sty g_trig
  clc
  adc #4
  sta g_tmp
  jsr random
  and #15
  cmp g_tmp
  bcs @x
  lda g_level              ; mas botellas a la vez en niveles altos
  lsr a
  clc
  adc #4
  cmp #NB
  bcc @m
  lda #NB
@m:
  tax
  dex
@f:
  lda b_k,x
  beq @new
  dex
  bpl @f
@x:
  rts
@new:
  jsr random
  jsr random
  lda rng
  and #127
  ldy #0
@k:
  cmp kind_cum,y
  bcc @kk
  iny
  bne @k
@kk:
  tya
  clc
  adc #1
  sta b_k,x
  lda kind_hp,y
  sta b_hp,x
  jsr random
  jsr random
  lda rng
  eor g_x
  cmp #208
  bcc @px
  sbc #104
@px:
  clc
  adc #20
  sta b_x,x
  lda #FIELD_TOP
  sta b_yh,x
  lda #0
  sta b_yl,x
  sta b_fl,x
  rts

fire:
  lda #8
  sta g_cool
  lda #0
  jsr @one
  lda g_triple
  beq @x
  lda #$FE
  jsr @one
  lda #2
@one:
  ldx #NS-1
@f:
  ldy s_y,x
  beq @put
  dex
  bpl @f
@x:
  rts
@put:
  sta s_dx,x
  lda g_x
  clc
  adc #8
  sta s_x,x
  lda #194
  sta s_y,x
  rts

; ------------------------------------------------------------
shots:
  ldx #NS-1
@l:
  lda s_y,x
  beq @n
  sec
  sbc #5
  cmp #FIELD_TOP
  bcc @kill
  sta s_y,x
  lda s_x,x
  clc
  adc s_dx,x
  sta s_x,x
  cmp #12
  bcc @kill
  cmp #240
  bcs @kill
  ldy #NB-1
@b:
  lda b_k,y
  beq @bn
  lda s_x,x
  sec
  sbc b_x,y
  clc
  adc #6
  cmp #13
  bcs @bn
  lda s_y,x
  sec
  sbc b_yh,y
  clc
  adc #6
  cmp #22
  bcs @bn
  lda #0
  sta s_y,x
  stx tmp2
  jsr hit
  ldx tmp2
  jmp @n
@bn:
  dey
  bpl @b
  bmi @n
@kill:
  lda #0
  sta s_y,x
@n:
  dex
  bpl @l
  rts

; Impacto en la botella Y
hit:
  lda #6
  sta b_fl,y
  tya
  tax
  dec b_hp,x
  beq @dead
  lda #2
  jmp burst
@dead:
  lda b_k,y
  sta tmp3
  lda #0
  sta b_k,y
  lda #5
  jsr burst
  jsr hud_dirty
  lda tmp3
  cmp #K_BOMB
  bne @good
  lda #0
  sta g_combo
  lda #1
  sta g_mult
  lda #14
  sta g_shake
  dec g_lives
  beq g_end
  rts
@good:
  cmp #K_POTION
  bne @g1
  ldx #150
  stx g_triple
@g1:
  cmp #K_ICE
  bne @g2
  ldx #120
  stx g_slow
@g2:
  ldx g_combo
  inx
  beq @cm
  stx g_combo
@cm:
  ; multiplicador = 1 + combo/5, hasta 8
  ldx #1
  lda g_combo
@d:
  sec
  sbc #5
  bcc @dd
  inx
  cpx #8
  bcc @d
@dd:
  stx g_mult
  ldy tmp3
@add:
  lda g_sclo
  clc
  adc kind_pts-1,y
  sta g_sclo
  bcc @nc
  inc g_schi
  bne @nc
  lda #$FF                 ; tope del puntaje
  sta g_schi
@nc:
  dex
  bne @add
  ; nivel: cada uno pide 400 puntos mas que el anterior
@lv:
  lda g_level
  cmp #MAXLEVEL
  bcs @x
  lda g_sclo
  cmp g_thlo
  lda g_schi
  sbc g_thhi
  bcc @x
  inc g_level
  ldx g_level
@th:
  lda g_thlo
  clc
  adc #40
  sta g_thlo
  bcc @t2
  inc g_thhi
@t2:
  dex
  bne @th
  jmp @lv
@x:
  rts

g_end:
  lda #1
  sta g_over
  lda #40
  sta g_cool
  lda #0
  sta scrx
  lda g_best
  cmp g_sclo
  lda g_best+1
  sbc g_schi
  bcs @x
  lda g_sclo
  sta g_best
  lda g_schi
  sta g_best+1
  lda #1
  sta g_new
@x:
msg_dirty:
  lda #1
  sta dirty+14
  sta dirty+16
  rts

; A chispas desde la botella Y (conserva Y)
burst:
  sta g_tmp
  ldx #NP-1
@l:
  lda p_t,x
  bne @n
  lda #20
  sta p_t,x
  lda b_x,y
  sta p_x,x
  lda b_yh,y
  clc
  adc #4
  sta p_y,x
  lda spark_x,x
  sta p_vx,x
  lda spark_y,x
  sta p_vy,x
  dec g_tmp
  beq @x
@n:
  dex
  bpl @l
@x:
  rts

; ------------------------------------------------------------
bottles:
  lda g_slow               ; con hielo se mueven 1 de cada 3 cuadros
  beq @go
  inc g_slowc
  lda g_slowc
  cmp #3
  bcs @z
  rts
@z:
  lda #0
  sta g_slowc
@go:
  ldx #NB-1
@l:
  lda b_fl,x
  beq @nf
  dec b_fl,x
@nf:
  ldy b_k,x
  beq @n
  cpy #K_POTION            ; la pocion se balancea
  bne @fall
  lda g_rot
  and #3
  bne @fall
  lda b_yh,x
  and #16
  beq @lf
  inc b_x,x
  bne @fall
@lf:
  dec b_x,x
@fall:
  lda kind_row-1,y
  clc
  adc g_level
  tay
  lda speed_lo-1,y
  clc
  adc b_yl,x
  sta b_yl,x
  lda speed_hi-1,y
  adc b_yh,x
  sta b_yh,x
  cmp #FLOOR
  bcc @n
  ldy b_k,x
  lda #0
  sta b_k,x
  cpy #K_BOMB
  beq @n
  tay
  sty g_combo              ; se escapo una botella buena
  iny
  sty g_mult
  jsr hud_dirty
@n:
  dex
  bpl @l
  rts

; ------------------------------------------------------------
; Texto
b_game:
  lda g_mode
  bne @sh
  jmp b_gmenu
@sh:
  cmp #3
  bne @game
  jmp b_result
@game:
  lda dscan
  cmp #4
  beq @score
  cmp #5
  beq @lives
  cmp #14
  jeq @m1
  cmp #16
  jeq @m2
  cmp #27
  beq @floor
  rts
@floor:
  jsr line_x
  inx
  inx
  ldy #28
  lda #204
@fl:
  jsr putt
  dey
  bne @fl
  rts
@score:
  lda #<t_score
  sta sptr
  lda #>t_score
  sta sptr+1
  lda #2
  jsr at_x
  jsr puts
  lda g_sclo
  sta tmp1
  lda g_schi
  sta tmp2
  jsr putscore
  ldy #1
  jsr skipstr
  lda #GRAY
  sta col
  lda #19
  jsr at_x
  jsr puts
  lda g_best
  sta tmp1
  lda g_best+1
  sta tmp2
  jmp putscore
@lives:
  lda #<t_lives
  sta sptr
  lda #>t_lives
  sta sptr+1
  lda #2
  jsr at_x
  jsr puts
  lda #RED
  sta col
  lda g_lives
  jsr puthex
  lda #WHITE
  sta col
  ldy #1
  jsr skipstr
  lda #11
  jsr at_x
  jsr puts
  lda g_level
  jsr putdec
  ldy #1
  jsr skipstr
  lda #22
  jsr at_x
  lda g_mult
  cmp #2
  bcc @x
  jsr puts
  lda g_mult
  jmp puthex
@x:
  rts
@m1:
  ldy g_over
  bne @show
  lda play
  bne @x
  ldy #2
  bne @show
@m2:
  lda #GRAY
  sta col
  ldy g_over
  beq @idle
  ldy #3
  lda g_new
  beq @show
  ldy #5
  bne @show
@idle:
  lda play
  bne @x
  ldy #4
@show:
  lda #<t_gmsg
  sta sptr
  lda #>t_gmsg
  sta sptr+1
  jsr skipstr
  lda #4
  jsr at_x
  jmp puts

; puntaje tmp1/tmp2 en decimal, mas un 0 final (se guarda dividido por 10)
putscore:
  ldy #4
@dig:
  lda #'0'
  sta tmp3
@s:
  lda tmp1
  sec
  sbc ten_lo,y
  sta tmp0
  lda tmp2
  sbc ten_hi,y
  bcc @put
  sta tmp2
  lda tmp0
  sta tmp1
  inc tmp3
  bne @s
@put:
  lda tmp3
  jsr putc
  dey
  bpl @dig
  lda #'0'
  jmp putc

; ------------------------------------------------------------
; Sprites
s_game:
  lda g_mode
  bne @sh
  jmp s_gmenu
@sh:
  cmp #1
  bne @no
  lda g_on
  bne @on
@no:
  rts
@on:
  ; canon
  lda g_x
  sta tmp0
  lda #204
  sta tmp1
  lda #21
  sta tmp2
  lda #0
  ldy g_triple
  beq @pc
  lda #1
@pc:
  sta tmp3
  ldy #3
@c:
  jsr spr
  lda tmp0
  clc
  adc #8
  sta tmp0
  inc tmp2
  dey
  bne @c
  ; botellas: el orden rota en cada cuadro porque la NES dibuja 8 sprites por linea
  lda #NB
  sta g_tmp
  lda g_rot
  and #NB-1
  tay
@b:
  lda b_k,y
  beq @bn
  lda b_fl,y
  and #2
  bne @bn
  ldx b_k,y
  lda kind_tile-1,x
  sta tmp2
  lda kind_pal-1,x
  sta tmp3
  lda b_x,y
  sta tmp0
  lda b_yh,y
  sta tmp1
  jsr spr
  lda tmp1
  clc
  adc #8
  sta tmp1
  inc tmp2
  jsr spr
@bn:
  iny
  tya
  and #NB-1
  tay
  dec g_tmp
  bne @b
  ; disparos
  lda #1
  sta tmp3
  lda #24
  sta tmp2
  ldy #NS-1
@s:
  lda s_y,y
  beq @sn
  sta tmp1
  lda s_x,y
  sta tmp0
  jsr spr
@sn:
  dey
  bpl @s
  ; chispas
  lda #25
  sta tmp2
  ldy #NP-1
@p:
  lda p_t,y
  beq @pn
  lda p_y,y
  sta tmp1
  lda p_x,y
  sta tmp0
  tya
  and #3
  sta tmp3
  jsr spr
@pn:
  dey
  bpl @p
  rts

; ------------------------------------------------------------
; Tablas.    clasica vino pocion hielo jarra oro bomba
kind_cum:  .byte 58, 78, 88, 97, 105, 109, 128
kind_hp:   .byte 1, 1, 1, 1, 3, 1, 1
kind_pts:  .byte 1, 2, 3, 2, 5, 10, 0      ; x10
kind_tile: .byte 7, 9, 11, 13, 15, 17, 19
kind_pal:  .byte 2, 3, 1, 0, 3, 1, 0
kind_row:  .byte 0, 10, 20, 30, 40, 50, 60
spark_x:   .byte $FE, 2, $FF, 1, 0, $FE, 1, 2
spark_y:   .byte $FF, $FF, $FE, $FE, $FD, 0, $FF, $FE
ten_lo:    .byte <1, <10, <100, <1000, <10000
ten_hi:    .byte >1, >10, >100, >1000, >10000
t_score:   .byte "SCORE ",0,"BEST ",0
t_lives:   .byte "LIVES ",0,"LEVEL ",0,"COMBO X",0
t_gmsg:    .byte 0,"       GAME OVER",0,"  START: PLAY THE SONG",0
           .byte "     A: PLAY AGAIN",0,"BOTTLES FALL TO THE BEAT",0
           .byte "NEW RECORD! A: PLAY AGAIN",0
