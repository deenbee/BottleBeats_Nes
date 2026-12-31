; ============================================================
;  LIV: modo en vivo. Lanza patrones, silencia pistas y repite pasos
;  curx+8 = 0-7; cury+8 = 0-3 patrones, 4-5 bateria, 6 bajo y synths
; ============================================================
u_live:
  ldx new
  lda pad
  and #B_B
  beq @free
  txa                      ; B: repetir (ver live_frame); con la cruceta, cuantos pasos
  and #B_R+B_U
  beq @1
  lda lv_len
  cmp #3
  bcs @1
  inc lv_len
@1:
  txa
  and #B_L+B_D
  beq @2
  lda lv_len
  beq @2
  dec lv_len
@2:
  lda #1
  sta dirty+23
  rts
@free:
  lda #7
  sta tmp0
  lda #6
  sta tmp1
  jsr move
  lda cury+8               ; la ultima fila tiene tres
  cmp #6
  bne @w
  lda curx+8
  cmp #3
  bcc @w
  lda new
  and #B_R
  bne @z
  lda #2
@z:
  and #2                   ; con derecha da la vuelta: B_R = 1 -> 0
  sta curx+8
@w:
  lda new
  bmi @a
  rts
@a:
  lda cury+8
  cmp #4
  bcs @mute
  asl a
  asl a
  asl a
  ora curx+8
  sta cur_pat              ; entra cuando termina el que suena
  jsr head_dirty
  lda play
  bne @on
  jsr toggle_play
  jmp live_pats
@on:
  lda #1                   ; si sonaba la cancion, la deja
  sta play
  rts
@mute:
  sbc #4                   ; C = 1
  tay
  asl a
  tax
  lda #1
  sta dirty+16,x
  ldx curx+8
  lda bits,x
  cpy #1
  beq @m2
  bcs @m3
  eor mute_d
  sta mute_d
  rts
@m2:
  eor mute_x
  sta mute_x
  rts
@m3:
  eor mute_m
  sta mute_m
  rts

live_pats:
  lda #1
  sta dirty+6
  sta dirty+8
  sta dirty+10
  sta dirty+12
  rts

; Todos los cuadros: repeticion mientras se aprieta B, y el patron que suena
live_frame:
  ldy #0
  lda scr
  cmp #8
  bne @rp
  lda play
  beq @vis
  lda pad
  and #B_B+B_SEL
  cmp #B_B
  bne @vis
  ldx lv_len
  ldy bits,x
@vis:
  ldx #$FF
  lda play
  beq @v
  ldx vis_pat
@v:
  cpx lv_pat
  beq @rp
  stx lv_pat
  jsr live_pats
@rp:
  sty rp_req
  rts

; ------------------------------------------------------------
b_live:
  lda #WHITE
  sta col
  lda dscan
  cmp #4
  beq @t0
  cmp #14
  beq @t1
  cmp #23
  beq @rep
  lsr a
  bcs @x
  sbc #2                   ; C = 0: linea/2 - 3
  bcc @x
  cmp #4
  jcc @pats
  sbc #5
  bcc @x
  cmp #3
  bcc @tracks
@x:
  rts
@t0:
  ldy #0
  beq @t
@t1:
  ldy #1
@t:
  jsr @text
  jmp puts
@text:
  lda #<t_live
  sta sptr
  lda #>t_live
  sta sptr+1
  jsr skipstr
  lda #1
  jmp at_x
@rep:
  ldy #2
  jsr @text
  jsr puts
  lda #0
  sta tmp2
@r:
  ldy #WHITE
  lda tmp2
  cmp lv_len
  bne @rw
  ldy #RED
@rw:
  sty col
  tay
  lda bits,y
  jsr puthex
  inx
  inx
  inc tmp2
  lda tmp2
  cmp #4
  bcc @r
  rts
; una fila de pistas: 0 y 1 bateria, 2 bajo y synths
@tracks:
  tay
  lda mute_d,y             ; mute_d, mute_m, mute_x van seguidos
  cpy #1
  bcc @mk
  lda mute_x
  cpy #2
  bcc @mk
  lda mute_m
@mk:
  sta tmp3
  tya
  asl a
  asl a
  asl a
  asl a
  sta tmp2                 ; primera letra
  lda #5
  jsr at_x
@tl:
  lda #RED
  lsr tmp3
  bcc @tc
  lda #GRAY
@tc:
  sta col
  ldy tmp2
  lda lv_names,y
  jsr putc
  iny
  lda lv_names,y
  jsr putc
  inx
  iny
  sty tmp2
  cpy #38
  bcs @tx
  tya
  and #15
  bne @tl
@tx:
  rts
; una fila de ocho patrones: verde el que suena, blanco los que tienen algo
@pats:
  asl a
  asl a
  asl a
  sta tmp2
  lda #5
  jsr at_x
@pl:
  stx tmp3
  ldy #RED
  lda tmp2
  cmp lv_pat
  beq @pc
  jsr pat_used
  ldy #WHITE
  bcs @pc
  ldy #GRAY
@pc:
  sty col
  ldx tmp3
  lda tmp2
  jsr putpat
  inx
  inc tmp2
  lda tmp2
  and #7
  bne @pl
  rts

; C = 1 si el patron A tiene algo
pat_used:
  tax
  lda pat_lo,x
  sta ptr
  lda pat_hi,x
  sta ptr+1
  lda pat2_lo,x
  sta sptr
  lda pat2_hi,x
  sta sptr+1
  ldx #15
@l:
  txa
  tay
  lda (ptr),y
  ora (sptr),y
  sta tmp1
  tya
  ora #32
  tay
  lda (ptr),y
  ora tmp1
  sta tmp1
  txa
  clc
  adc #80
  tay
  lda (ptr),y
  ora tmp1
  sta tmp1
  txa
  ora #128
  tay
  lda (ptr),y
  ora tmp1
  bne @y
  dex
  bpl @l
  clc
  rts
@y:
  sec
  rts

; ------------------------------------------------------------
s_live:
  lda curx+8               ; cursor
  jsr lv_x
  ldx cury+8
  lda lv_y,x
  sta tmp1
  ldy #2
  jsr under
  lda play                 ; flecha en el patron elegido: titila hasta que entra
  beq @ar
  lda vis_pat
  cmp cur_pat
  beq @leds
  lda frame
  and #8
  beq @leds
@ar:
  lda cur_pat
  and #7
  jsr lv_x
  sbc #7                   ; C = 0
  sta tmp0
  lda cur_pat
  lsr a
  lsr a
  lsr a
  tax
  lda lv_y,x
  sta tmp1
  lda #5
  sta tmp2
  lda #1
  sta tmp3
  jsr spr
@leds:
  lda #6
  sta tmp2
  lda #0
  sta tmp3
  lda rp_req
  beq @nr
  lda lv_len               ; repitiendo: luz junto al numero
  asl a
  adc lv_len
  asl a
  asl a
  asl a
  adc #80
  sta tmp0
  lda #184
  sta tmp1
  jsr spr
@nr:
  ldy #18
@l:
  lda led,y
  beq @n
  tya
  ldx #4
  cmp #8
  bcc @p
  ldx #6
  sbc #8
  cmp #3
  bcc @p
  ldx #5
  sbc #3
@p:
  pha
  lda lv_y,x
  sta tmp1
  pla
  jsr lv_x
  sbc #7                   ; C = 0
  sta tmp0
  jsr spr
@n:
  dey
  bpl @l
  rts
; tmp0 = A = x en puntos de la columna A. C = 0
lv_x:
  sta tmp0
  asl a
  adc tmp0
  adc #5
  asl a
  asl a
  asl a
  sta tmp0
  rts

lv_y:      .byte 49,65,81,97,129,145,161
lv_names:  .byte "KISNHCHOCPTMPCSMRMCBCHCLSHCRRDCVBAS1S2"
t_live:    .byte "PATTERNS",0,"TRACKS",0,"REPEAT    ",0
