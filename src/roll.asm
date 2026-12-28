; ============================================================
;  Pestana ROL: piano roll de BASS, SYN1 y SYN2, de a una pista
;  Edita las mismas celdas que TRK. Se ven 20 notas; la vista sigue al cursor por las 5 octavas
; ============================================================
RL_ROWS = 20
RL_KEY = 210               ; tiles: tecla blanca y negra, celda (4), nota, cola y fuera del patron
RL_OFF = 212
RL_NOTE = 216
RL_TAIL = 217
RL_DIM = 218

.bss
rl_trk:    .res 1          ; pista: 0 bajo, 1 y 2 synths
rl_top:    .res 1          ; nota de la fila de arriba (0-59)
rl_pit:    .res 3          ; nota del cursor en cada pista
.code

u_roll:
  jsr set_ptr
  lda pad
  and #B_B
  jne @mod
  lda new                  ; paso
  and #B_R
  beq @1
  inc curx+7
@1:
  lda new
  and #B_L
  beq @2
  dec curx+7
@2:
  lda curx+7
  and #15
  sta curx+7
  ldx rl_trk               ; nota
  lda new
  and #B_U
  beq @3
  lda rl_pit,x
  cmp #59
  bcs @3
  inc rl_pit,x
@3:
  lda new
  and #B_D
  beq @4
  lda rl_pit,x
  beq @4
  dec rl_pit,x
@4:
  jsr roll_view
  beq @same
  jsr roll_dirty
@same:
  lda #1
  sta dirty+26
  lda new
  bmi @a
  rts
; A: pone la nota; sobre la misma nota pasa a OFF, y de OFF a vacio, como en TRK
@a:
  ldx rl_trk
  lda rl_pit,x
  clc
  adc #2
  sta last_note,x
  sta tmp2
  jsr roll_cell
  jsr roll_dirty
  lda (ptr),y
  cmp #2
  bcs @has
  jmp toggle_note
@has:
  cmp tmp2
  beq @off
  lda tmp2                 ; otra nota: cambia la altura y conserva el instrumento
  sta (ptr),y
  sta pv_note
  jsr plus16
  lda (ptr),y
  sta pv_inst
  jsr plus16
  lda (ptr),y
  sta pv_par
  jmp preview_x
@off:
  lda #1
  sta (ptr),y
  rts
@mod:
  lda new
  and #B_L+B_R
  beq @inst
  ldx rl_trk               ; B + izquierda o derecha: otra pista
  and #B_R
  beq @l
  inx
  cpx #3
  bcc @t
  ldx #0
  beq @t
@l:
  dex
  bpl @t
  ldx #2
@t:
  stx rl_trk
  jsr roll_focus
  jmp all_dirty
@inst:                     ; B + arriba o abajo: instrumento
  lda new
  and #B_U+B_D
  beq @x
  ldx #1
  and #B_U
  bne @i1
  ldx #$FF
@i1:
  stx tmp2
  lda #1
  sta dirty+26
  jsr roll_cell
  lda (ptr),y
  cmp #2
  bcc @next                ; sin nota: el de la proxima que se ponga
  sta pv_note
  jsr plus16
  lda (ptr),y
  clc
  adc tmp2
  and #15
  sta last_inst,x
  lda (ptr),y
  and #$F0
  ora last_inst,x
  sta (ptr),y
  sta pv_inst
  jsr plus16
  lda (ptr),y
  sta pv_par
  jmp preview_x
@next:
  lda last_inst,x
  clc
  adc tmp2
  and #15
  sta last_inst,x
@x:
  rts

; X = pista, Y = celda bajo el cursor
roll_cell:
  ldx rl_trk
  lda voff,x
  clc
  adc curx+7
  tay
  rts

; la vista sigue al cursor. Z = 0 si se movio
roll_view:
  ldx rl_trk
  ldy rl_top
  lda rl_pit,x
  cmp rl_top
  bcc @1
  sta rl_top               ; por encima
@1:
  clc
  adc #RL_ROWS-1
  cmp rl_top
  bcs @2
  sta rl_top               ; por debajo
@2:
  lda rl_top
  cmp #RL_ROWS-1
  bcs @3
  lda #RL_ROWS-1
@3:
  cmp #60
  bcc @4
  lda #59
@4:
  sta rl_top
  cpy rl_top
  rts

roll_dirty:                ; la grilla y sus datos. Conserva X e Y
  txa
  pha
  ldx #22
  lda #1
@l:
  sta dirty+4,x
  dex
  bpl @l
  pla
  tax
  rts

; al entrar, o al cambiar de pista o de patron: centra la vista en las notas que haya
roll_focus:
  jsr set_ptr
  ldx rl_trk
  ldy voff,x
  lda #0
  sta tmp0                 ; primera
  sta tmp1                 ; la mas alta
  lda #$FF
  sta tmp2                 ; la mas baja
  lda #16
  sta tmp3
@l:
  lda (ptr),y
  cmp #2
  bcc @n
  cmp tmp1
  bcc @lo
  sta tmp1
@lo:
  cmp tmp2
  bcs @f
  sta tmp2
@f:
  ldx tmp0
  bne @n
  sta tmp0
@n:
  iny
  dec tmp3
  bne @l
  ldx rl_trk
  lda tmp0
  bne @some
  lda last_note,x          ; vacia: la ultima nota usada
  sta tmp1
  sta tmp2
@some:
  sec
  sbc #2
  sta rl_pit,x
  lda tmp1
  clc
  adc tmp2
  lsr a
  clc
  adc #RL_ROWS/2-2
  sta rl_top
  jmp roll_view

; ------------------------------------------------------------
b_roll:
  lda dscan
  cmp #3
  bne @g
  lda #WHITE
  sta col
  lda #8
  jsr at_x
  lda #<t_steps
  sta sptr
  lda #>t_steps
  sta sptr+1
  jmp puts
@g:
  cmp #26
  jeq roll_info
  cmp #24
  jeq roll_offs
  sec
  sbc #4
  bcs @c1
@x:
  rts
@c1:
  cmp #RL_ROWS
  bcs @x
  sta tmp3                 ; fila
  jsr set_ptr
  lda rl_top
  sec
  sbc tmp3
  sta tmp1                 ; nota de la fila
@m:
  cmp #12
  bcc @o
  sbc #12
  bcs @m
@o:
  tay
  lda blackkey,y
  sta tmp2                 ; 2 = tecla negra
  beq @w
  lda #GRAY
@w:
  cpy #0
  bne @w2
  lda #RED                 ; los DO, con el color de la pista
@w2:
  sta col
  lda #3
  jsr at_x
  lda tmp1
  clc
  adc #2
  pha
  ldy rl_trk
  jsr putnote
  lda tmp2
  lsr a
  clc
  adc #RL_KEY
  jsr putt
  inx
  pla
  sta tmp1                 ; valor de celda de la fila
  ldy cur_pat
  lda s_plen,y
  sta lplen
  ldy rl_trk
  lda voff,y
  tay
  lda #0
  sta lstep
  sta lbit                 ; la nota que viene sonando
  lda #8
  sta tmp0
@l:
  lda lstep
  cmp lplen
  bcs @dim
  lda (ptr),y
  beq @hold
  sta lbit
  cmp tmp1
  bne @empty
  lda #RL_NOTE
  bne @put
@hold:
  lda lbit
  cmp tmp1
  bne @empty
  lda #RL_TAIL
  bne @put
@dim:
  lda #RL_DIM
  bne @put
@empty:
  lda lstep
  and #4
  lsr a
  lsr a
  ora tmp2
  clc
  adc #RL_OFF
@put:
  sta LBUF,x
  inx
  iny
  inc lstep
  lda lstep
  cmp #16
  bne @l
  ; a la derecha, las tres pistas: filas 0, 2 y 4
  lda tmp3
  lsr a
  bcs @nt
  cmp #3
  bcs @nt
  sta tmp1
  lda #RED
  sta col
  lda #26
  jsr at_x
  ldy tmp1
  lda #' '
  cpy rl_trk
  bne @cur
  lda #'>'
@cur:
  jsr putc
  tya
  asl a
  asl a
  tay
  lda #4
  sta tmp3
@nm:
  lda lane_names+32,y
  jsr putc
  iny
  dec tmp3
  bne @nm
@nt:
  rts

roll_offs:                 ; fila de los OFF, que cortan la nota
  lda #WHITE
  sta col
  lda #3
  jsr at_x
  lda #1
  ldy #0
  jsr putnote
  jsr set_ptr
  ldy rl_trk
  lda voff,y
  tay
  lda #8
  jsr at_x
  lda #16
  sta tmp3
@ol:
  lda (ptr),y
  cmp #1
  bne @dot
  lda #RED
  sta col
  lda #'X'
  bne @op
@dot:
  lda #GRAY
  sta col
  lda #'.'
@op:
  jsr putc
  iny
  dec tmp3
  bne @ol
  rts

roll_info:                 ; nota del cursor e instrumento
  jsr set_ptr
  lda #2
  jsr at_x
  ldy rl_trk
  lda rl_pit,y
  clc
  adc #2
  jsr putnote
  inx
  lda #WHITE
  sta col
  lda #<t_rlinst
  sta sptr
  lda #>t_rlinst
  sta sptr+1
  jsr puts
  stx tmp2
  jsr roll_cell
  lda (ptr),y
  cmp #2
  bcc @nx
  jsr plus16
  lda (ptr),y
  jmp @in
@nx:
  lda last_inst,x
@in:
  ldx #WHITE
  stx col
  ldx tmp2
  jmp puthex

s_roll:
  lda curx+7
  asl a
  asl a
  asl a
  clc
  adc #64
  sta tmp0
  ldx rl_trk
  lda rl_top
  sec
  sbc rl_pit,x
  asl a
  asl a
  asl a
  clc
  adc #32
  sta tmp1
  lda #26
  sta tmp2
  lda #1
  sta tmp3
  jsr spr
  ldx rl_trk               ; luz de la pista
  lda led+8,x
  beq @nl
  txa
  asl a
  asl a
  asl a
  asl a
  clc
  adc #32
  sta tmp1
  lda #248
  sta tmp0
  lda #6
  sta tmp2
  lda #0
  sta tmp3
  jsr spr
@nl:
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
  adc #64
  sta tmp0
  lda #26
  sta tmp1
  lda #4
  sta tmp2
  lda #0
  sta tmp3
  jsr spr
  lda #186
  sta tmp1
  jmp spr
@x:
  rts
blackkey:  .byte 0,2,0,2,0,0,2,0,2,0,2,0
