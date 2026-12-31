; ============================================================
;  Pestana MIX: volumen, mute, solo y vumetro de cada pista
;  s_mix guarda atenuacion (0 = maximo): las canciones viejas, con ceros, suenan igual
; ============================================================
VU_OFF = 205
VU_ON = 206
VU_PK = 207
F_LINE = 208
F_KNOB = 209
VQ = 5                     ; vumetros que entran en un vblank
VBUF = $0700
VU_COL = 10

.bss
vin:       .res 11         ; nivel que suena ahora (0-15)
vu:        .res 11         ; nivel mostrado (0-16)
vpk:       .res 11         ; pico (0-16)
vph:       .res 11         ; cuadros de retencion del pico
vdirty:    .res 11
vscan:     .res 1
vq_n:      .res 1
vq_hi:     .res 5
vq_lo:     .res 5
.code

u_mix:
  lda #0
  sta tmp0
  lda #10
  sta tmp1
  lda new
  and #B_U+B_D
  beq @a
  jsr lane_move
@a:
  lda new
  bpl @vol
  lda pad
  and #B_B
  bne @solo
  jmp toggle_mute
@solo:
  ; silencia todo menos esta pista; si ya estaba asi, devuelve todas
  lda #$FF
  sta tmp0
  sta tmp2
  lda #7
  sta tmp1
  ldx cury+6
  cpx #8
  bcs @sm
  lda bits,x
  eor #$FF
  bit drpg
  bmi @s2
  sta tmp0
  jmp @sc
@s2:
  sta tmp2
  jmp @sc
@sm:
  lda bits-8,x
  eor #7
  sta tmp1
@sc:
  lda tmp0
  cmp mute_d
  bne @ss
  lda tmp1
  cmp mute_m
  bne @ss
  lda tmp2
  cmp mute_x
  bne @ss
  lda #0
  sta tmp0
  sta tmp1
  sta tmp2
@ss:
  lda tmp0
  sta mute_d
  lda tmp1
  sta mute_m
  lda tmp2
  sta mute_x
  jmp all_dirty
@vol:
  lda cury+6
  jsr mix_row
  lda fixed,x              ; triangle y DMC no tienen control de volumen
  bne @x
  ldy #0
  lda new
  and #B_R
  beq @1
  sec
  lda (sptr),y
  beq @1
  sbc #1
  sta (sptr),y
@1:
  lda new
  and #B_L
  beq @2
  lda (sptr),y
  cmp #15
  bcs @2
  adc #1
  sta (sptr),y
@2:
  ldx cury+6
  ldy lane_y,x
  lda #1
  sta dirty,y
  sta dirty+1,y
@x:
  rts

; sptr = atenuacion de la fila A de la pantalla, X = fila del motor
mix_row:
  jsr lane_ix
  tax
  clc
  adc #<s_mix
  sta sptr
  lda #>s_mix
  adc #0
  sta sptr+1
  cpx #LANE2
  bcc @x
  txa
  clc
  adc #<(s_mix2-LANE2)
  sta sptr
  lda #>(s_mix2-LANE2)
  adc #0
  sta sptr+1
@x:
  rts

; ------------------------------------------------------------
b_mix:
  lda dscan
  ldy #10
@f:
  cmp #3
  jeq page_tag
  cmp lane_y,y
  beq @top
  dey
  bpl @f
  sec
  sbc #1
  ldy #10
@g:
  cmp lane_y,y
  beq @bot
  dey
  bpl @g
  rts
@bot:
  ; fader
  sty tmp2
  tya
  jsr mix_row
  lda fixed,x
  bne @x
  lda #VU_COL
  jsr at_x
  ldy #16
  lda #F_LINE
@fl:
  jsr putt
  dey
  bne @fl
  ldy #0
  lda (sptr),y
  eor #15
  clc
  adc #VU_COL
  jsr at_x
  lda #F_KNOB
  jmp putt
@x:
  rts
@top:
  sty tmp1
  jsr lane_label
  ; volumen
  lda #WHITE
  sta col
  inx
  stx tmp3
  lda tmp1
  jsr mix_row
  lda fixed,x
  php
  ldx tmp3
  plp
  bne @fix
  ldy #0
  lda (sptr),y
  eor #15
  jsr puthex
  jmp @mt
@fix:
  lda #GRAY
  sta col
  lda #'-'
  jsr putc
@mt:
  lda tmp1
  jsr is_muted
  beq @vu
  lda #RED
  sta col
  lda #27
  jsr at_x
  lda #<t_mute
  sta sptr
  lda #>t_mute
  sta sptr+1
  jsr puts
@vu:
  lda #VU_COL
  jsr at_x
  stx ptr
  lda #>LBUF
  sta ptr+1
  ldx tmp1
; 16 segmentos del vumetro X en (ptr)
vu_put:
  ldy #0
@l:
  tya
  cmp vu,x
  lda #VU_ON
  bcc @st
  iny
  tya
  dey
  cmp vpk,x
  bne @off
  lda #VU_PK
  bne @st
@off:
  lda #VU_OFF
@st:
  sta (ptr),y
  iny
  cpy #16
  bne @l
  rts

; Atributos de color (filas 30 y 31 de la tabla de nombres): una tabla de 64 bytes por pantalla
b_attr:
  bit g_room
  bmi @t
  lsr a                    ; en un cuarto: 30 la primera mitad, 31 la segunda
  lda #0
  bcc @r
  lda #32
@r:
  jmp room_attr
@t:
  pha
  ldx scr
  cpx #8
  bne @nl
  ldx #10                  ; LIV va detras de las tres de ROL
@nl:
  cpx #7
  bne @s
  txa                      ; ROL: una por pista
  clc
  adc rl_trk
  tax
@s:
  lda attr_lo,x
  sta sptr
  lda attr_hi,x
  sta sptr+1
  pla
  lsr a
  ldy #0
  bcc @go
  ldy #32
@go:
  jsr line_x
@l:
  lda (sptr),y
  sta LBUF,x
  inx
  iny
  tya
  and #31
  bne @l
  rts

; ------------------------------------------------------------
; Balistica y cola de dibujo, una vez por cuadro
vu_frame:
  lda scr
  cmp #6
  beq @go
  rts
@go:
  lda #0
  ldx #10
@c:
  sta vin,x
  dex
  bpl @c
  lda n_on
  beq @nt
  lda n_lane
  jsr vis_lane
  bcs @nt
  lda n_vol
  sta vin,x
@nt:
  lda t_on
  beq @bass
  lda t_lane
  jsr vis_lane
  bcs @dmc                 ; la bateria le quita el triangle al bajo
  lda #13
  sta vin,x
  bne @dmc
@bass:
  lda v_vol
  beq @dmc
  lda #13
  sta vin+8
@dmc:
  lda dmc_t
  beq @syn
  lda drpg
  bne @syn
  lda #15
  sta vin+7
@syn:
  lda v_vol+1
  sta vin+9
  lda v_vol+2
  sta vin+10
  ldx #10
@l:
  lda vin,x
  beq @z
  clc
  adc #1
@z:
  cmp vu,x
  beq @pk
  bcc @fall
  sta vu,x
  bcs @ch
@fall:
  lda frame
  lsr a
  bcs @pk
  dec vu,x
@ch:
  lda #1
  sta vdirty,x
@pk:
  lda vu,x
  cmp vpk,x
  bcc @hold
  sta vpk,x
  lda #30
  sta vph,x
  bne @n
@hold:
  lda vph,x
  beq @drop
  dec vph,x
  bne @n
@drop:
  lda #4                   ; despues de la retencion baja un segmento cada 4 cuadros
  sta vph,x
  dec vpk,x
  lda #1
  sta vdirty,x
@n:
  dex
  bpl @l
  ; si este cuadro ya lleva lineas de texto, los vumetros esperan
  lda lb_hi
  ora lb_hi+1
  bne @x
  sta tmp2                 ; cantidad en cola
  sta ptr
  lda #>VBUF
  sta ptr+1
  lda #11
  sta tmp3
@q:
  ldx vscan
  dex
  bpl @s
  ldx #10
@s:
  stx vscan
  lda vdirty,x
  beq @nq
  lda #0
  sta vdirty,x
  ldy tmp2
  lda lane_y,x
  lsr a
  lsr a
  lsr a
  ora #$20
  sta vq_hi,y
  lda lane_y,x
  asl a
  asl a
  asl a
  asl a
  asl a
  ora #VU_COL
  sta vq_lo,y
  jsr vu_put
  lda ptr
  clc
  adc #16
  sta ptr
  inc tmp2
  lda tmp2
  cmp #VQ
  bcs @done
@nq:
  dec tmp3
  bne @q
@done:
  lda tmp2
  sta vq_n
@x:
  rts

; fila del motor A -> X = fila de la pantalla. C = 1 si es de la otra pagina
vis_lane:
  ldx drpg
  bne @2
  tax
  cmp #8
  rts
@2:
  sec
  sbc #LANE2
  tax
  cmp #8                   ; las de la primera quedan por encima de 8
  rts

spr_mix:
  ldx cury+6
  lda lane_y,x
  asl a
  asl a
  asl a
  sta tmp1
  lda #6
  sta tmp0
  lda #1
  sta tmp3
  lda #5
  sta tmp2
  jmp spr

fixed:     .byte 1,0,0,0,0,1,0,1,1,0,0, 0,1,1,1,0,0,0,1
; orden de las pestanas: SEQ TRK ROL SYN MIX LIV SONG DEMO GAME
tab_ord:   .byte 0,1,7,2,6,8,3,4,5
tab_next:  .byte 1,7,6,4,5,0,8,2,3
tab_prev:  .byte 5,0,7,8,3,4,2,1,6
