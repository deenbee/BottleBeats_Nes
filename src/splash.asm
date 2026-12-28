; ============================================================
;  Pantalla de inicio: la botella vierte pads que se apilan. Dura unos 4 segundos;
;  cualquier boton la salta. Corre sin NMI, antes de preparar la interfaz.
;  Banco 2, junto con sus datos (tools/splash.py). CHR 10 (imagen) y 11 (pads)
; ============================================================
sp_t = $0700               ; cuadro
sp_lv = $0701              ; nivel de brillo 0-3
sp_p = $0702               ; punto del primer pad
sp_k = $0703               ; pads ya apilados
sp_wait = $0704            ; cuadros hasta el proximo
sp_out = $0705             ; apagandose
sp_top = $0706             ; altura de la pila
sp_new = $0707             ; hay un pad de la pila para dibujar

SP_FRAMES = 220

splash:
  lda #10
  jsr chr_set
  bit $2002
  lda #$20
  sta $2006
  lda #0
  sta $2006
  sta sp_t
  sta sp_lv
  sta sp_p
  sta sp_k
  sta sp_out
  sta sp_new
  sta ptr
  lda #>sp_nt
  sta ptr+1
  lda #<sp_nt
  sta ptr
  ldx #4
  ldy #0
@nt:
  lda (ptr),y
  sta $2007
  iny
  bne @nt
  inc ptr+1
  dex
  bne @nt
  lda #216
  sta sp_top
  lda #58
  sta sp_wait
  jsr oam_clear
  bit $2002
@frame:
  bit $2002
  bpl @frame
  ; --- vblank
  lda #0
  sta $2003
  lda #>OAM
  sta $4014
  lda #$3F
  sta $2006
  lda #0
  sta $2006
  lda sp_lv
  asl a
  asl a
  asl a
  asl a
  asl a
  tax
  ldy #32
@pl:
  lda sp_pals,x
  sta $2007
  inx
  dey
  bne @pl
  lda sp_new               ; dibuja en el fondo el pad recien apilado
  beq @np
  ldx sp_k
  lda sp_lhi-1,x
  sta $2006
  lda sp_llo-1,x
  sta $2006
  lda sp_lt-1,x
  sta $2007
  lda sp_ly-1,x
  sta sp_top
  lda #0
  sta sp_new
@np:
  lda #0
  sta $2006
  sta $2006
  sta $2005
  sta $2005
  lda #$08
  sta $2000
  lda #$1E
  sta $2001
  jsr sp_step
  ; brillo: un nivel cada 4 cuadros
  inc sp_t
  lda sp_t
  and #3
  bne @keys
  lda sp_out
  bne @down
  lda sp_lv
  cmp #3
  beq @keys
  inc sp_lv
  bne @keys
@down:
  lda sp_lv
  beq @end
  dec sp_lv
@keys:
  lda sp_t
  cmp #SP_FRAMES
  bcs @bye
  jsr pad_once
  lda tmp0
  jeq @frame
@bye:
  lda #1
  sta sp_out
  jmp @frame
@end:
  sta $2001
  sta $2000
  ldx #60                  ; el boton que la salto no cuenta en el programa: espera a que se suelte, 1 segundo como mucho
@rel:
  bit $2002
  bpl @rel
  jsr pad_once
  lda tmp0
  beq @done
  dex
  bne @rel
@done:
  lda #0
  jmp chr_set

; un cuadro: avanza los pads que caen y cuenta los de la pila
sp_step:
  dec sp_wait
  bne @fall
  lda #3
  sta sp_wait
  lda sp_k
  cmp #SP_PILE
  bcs @fall
  inc sp_k
  inc sp_new
@fall:
  lda sp_p
  clc
  adc #2
  cmp #SP_PTS
  bcc @p
  sbc #SP_PTS
@p:
  sta sp_p
  sta tmp1                 ; punto de este pad
  lda #SP_N
  sta tmp2
  ldx #0                   ; lugar en OAM
@l:
  ldy tmp1
  lda sp_t                 ; al principio salen de a uno: todavia no llego
  asl a
  bcs @go
  cmp tmp1
  bcc @hide
@go:
  lda sp_py,y
  cmp sp_top               ; llego a la pila
  bcs @hide
  sta OAM,x
  lda sp_pt,y
  sta OAM+1,x
  lda sp_px,y
  ldy tmp2
  clc
  adc sp_dx-1,y
  sta OAM+3,x
  lda sp_dc-1,y
  sta OAM+2,x
  bcc @n
@hide:
  lda #$F0
  sta OAM,x
@n:
  inx
  inx
  inx
  inx
  lda tmp1
  clc
  adc #SP_GAP
  cmp #SP_PTS
  bcc @w
  sbc #SP_PTS
@w:
  sta tmp1
  dec tmp2
  bne @l
  rts
