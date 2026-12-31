; ============================================================
;  Cuartos de fondo de Bottle Shooter, uno por nivel, y los que los cruzan.
;  Cada cuarto tiene su banco de CHR (4 a 9) con las letras blancas y sus tiles;
;  los mapas estan en el banco 3 de PRG: 704 bytes (filas 6 a 27) y 64 de atributos
; ============================================================
RM_N = 6
RM_CHR = 4
WK_FEET = 204

.bss
g_room:    .res 1          ; cuarto cargado, $FF ninguno
wk_who:    .res 1          ; quien cruza
wk_x:      .res 2          ; lo que avanzo desde su lado, en medios puntos
wk_dir:    .res 1          ; 0 hacia la derecha, $40 hacia la izquierda (espejado)
.code

; en cada cuadro: carga el cuarto que corresponde al nivel, o vuelve a los tiles de la interfaz
room_check:
  ldx #$FF
  lda scr
  cmp #5
  bne @w
  lda g_mode
  cmp #1
  bne @w
  ldx g_level
  beq @w                   ; todavia no empezo
  dex
  txa
@m:
  cmp #RM_N
  bcc @r
  sbc #RM_N
  bcs @m
@r:
  tax
@w:
  cpx g_room
  bne @new
  rts
@new:
  ldy g_room
  stx g_room
  iny                      ; recien entra al juego
  bne @in
  jsr walk_in
@in:
  lda #0                   ; pantalla apagada: un parpadeo de unos cuadros
  sta $2001
  lda g_room
  bmi @back
  clc
  adc #RM_CHR
  jsr chr_bg
  lda g_room
  clc
  adc #4                   ; paletas 4 en adelante
  jsr @pal
  jsr room_vram
  jmp all_dirty            ; la interrupcion vuelve a encender la pantalla, ya con la paleta nueva
@back:
  lda #0
  jsr chr_bg
  lda #0
  jsr @pal
  bit $2002                ; que no se vean las letras con los tiles cambiados
  lda #$20
  sta $2006
  lda #0
  sta $2006
  ldx #4
  tay
@z:
  sta $2007
  iny
  bne @z
  dex
  bne @z
  jmp all_dirty
@pal:
  sta palcur
  sta palq
  rts

; C = 1 si en las filas 14 a 17 hay un mensaje: ahi el cuarto deja lugar
room_msg:
  lda g_over
  bne @y
  lda play
  bne @n
@y:
  sec
  rts
@n:
  clc
  rts

; la fila dscan (6 a 27) del cuarto, o vacia si va el mensaje
room_line:
  lda g_room
  bmi @x
  lda dscan
  cmp #6
  bcc @x
  cmp #28
  bcs @x
  cmp #14
  bcc @go
  cmp #18
  bcs @go
  jsr room_msg
  bcs @x
@go:
  jsr line_x
  lda dscan
  sec
  sbc #6
  jmp room_copy
@x:
  rts

; atributos del cuarto: A = 0 la primera mitad, 32 la segunda. Bajo un mensaje, la paleta del texto
room_attr:
  sta tmp0
  jsr line_x
  lda tmp0
  clc
  adc #$C0                 ; van despues de los 704 bytes del mapa
  sta sptr
  lda #2
  jsr room_attrs
  jsr room_msg
  bcc @x
  jsr line_x
  ldy #8
  lda tmp0
  beq @hi
@lo:
  lda LBUF,x               ; filas 16 y 17
  and #$F0
  sta LBUF,x
  inx
  dey
  bne @lo
@x:
  rts
@hi:
  lda LBUF+24,x            ; filas 14 y 15
  and #$0F
  sta LBUF+24,x
  inx
  dey
  bne @hi
  rts

; ------------------------------------------------------------
; Van ultimos en la lista de sprites: si una linea junta mas de 8, se recortan ellos y no una botella
walk_in:                   ; el proximo, unos segundos antes de asomar
  lda #<-296
  sta wk_x
  lda #>-296
  sta wk_x+1
  jsr random               ; 0 a 63: el sentido, al azar
  and #1
  beq @d
  lda #$40
@d:
  sta wk_dir
  rts

walker:
  lda g_room
  jmi @x
  lda wk_who
  asl a
  adc wk_who
  tax
  lda wk_x
  clc
  adc wk_tab+2,x
  sta wk_x
  bcc @c
  inc wk_x+1
@c:
  lda wk_x+1
  bmi @draw
  cmp #2
  bcc @draw
  ldx wk_who               ; salio por el otro lado
  inx
  cpx #WK_N
  bcc @who
  ldx #0
@who:
  stx wk_who
  jmp walk_in
@draw:
  lda wk_x+1               ; ptr = x en puntos, con signo
  cmp #$80
  ror a
  sta ptr+1
  lda wk_x
  ror a
  sta ptr
  and #8                   ; un paso cada 8 puntos
  sta tmp3
  lda wk_tab+1,x
  pha
  lda wk_tab,x
  sta tmp2
  pha
  lda #WK_FEET-48
  ldy tmp3
  beq @b
  lda #WK_FEET-47          ; con las piernas abiertas el cuerpo baja 1 punto
@b:
  sta tmp1
  sty g_tmp
  lda #4
  jsr @part
  lda #WK_FEET-16
  sta tmp1
  pla
  clc
  adc #12
  ldy g_tmp
  bne @open                ; abiertas: 12 a 17; juntas: 18 a 23
  adc #6
@open:
  sta tmp2
  lda #2
  jsr @part
  pla
  beq @x
  lda ptr                  ; el perro va adelante: 24 a 29 y 30 a 35
  clc
  adc #24
  sta ptr
  bcc @d
  inc ptr+1
@d:
  lda tmp2                 ; ya avanzo 6
  clc
  adc #6
  sta tmp2
  lda #WK_FEET-16
  sta tmp1
  lda #2
  jmp @part
@x:
  rts
; A filas de 3 tiles desde tmp2, en x = ptr, y = tmp1
@part:
  sta line
@row:
  lda ptr
  sta tmp0
  lda ptr+1
  sta col                  ; parte alta de la x: 0 si esta en la pantalla
  ldy #3
@c3:
  lda col
  bne @off
  ldx tmp2
  lda wk_pal-WK_TILE,x
  ora wk_dir               ; el mismo bit espeja el sprite
  sta tmp3
  lda oamx                 ; 0: ya no quedan sprites
  beq @off
  bit wk_dir
  bvs @left
  jsr spr
  jmp @off
@left:                     ; la misma cuenta, desde el borde derecho
  lda tmp0
  pha
  lda #248
  sec
  sbc tmp0
  bcc @l0
  sta tmp0
  jsr spr
@l0:
  pla
  sta tmp0
@off:
  inc tmp2
  lda tmp0
  clc
  adc #8
  sta tmp0
  bcc @nc
  inc col
@nc:
  dey
  bne @c3
  lda tmp1
  clc
  adc #8
  sta tmp1
  dec line
  bne @row
  rts
