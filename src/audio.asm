; ============================================================
;  Motor de audio: se ejecuta una vez por cuadro dentro del NMI
;  voz 0 = bajo (triangle), 1 = pulse 1, 2 = pulse 2
; ============================================================
audio:
  lda rng                  ; LFSR de 8 bits
  asl a
  bcc @r
  eor #$1D
@r:
  sta rng

  lda stop_req
  beq @nostop
  lda #0
  sta stop_req
  ldx #2
@rel:
  lda v_stage,x
  beq @r1
  lda #3
  sta v_stage,x
@r1:
  dex
  bpl @rel
@nostop:

  lda play
  beq @idle
  lda a_start
  beq @tick
  lda #0
  sta a_start
  sta rp_on
  sta acc_lo
  sta acc_hi
  jsr set_thr0
  jsr do_step
  jmp @idle
@tick:
  lda acc_lo
  clc
  adc s_bpm
  sta acc_lo
  bcc @nc
  inc acc_hi
@nc:
  lda acc_lo
  sec
  sbc thr_lo
  tax
  lda acc_hi
  sbc thr_hi
  bcc @idle
  sta acc_hi
  stx acc_lo
  jsr set_thr
  jsr do_step
@idle:
  lda dmc_t
  beq @nd
  dec dmc_t
@nd:
  jsr do_preview
  jsr drums_out
  ldx #2
@v:
  jsr voice
  dex
  bpl @v
  jsr voices_out
  ldx #18
@ld:
  lda led,x
  beq @ln
  dec led,x
@ln:
  dex
  bpl @ld
  rts

; pasos/cuadro = BPM*4/60 / fps = BPM / (fps*15): 901 a 60 Hz, 750 a 50 Hz
; El swing alarga los pasos impares (1,3,5...) y acorta los pares
set_thr:
  lda s_swing
  asl a
  asl a
  asl a
  asl a
  sta at0
  lda a_step               ; paso que esta por sonar
  lsr a
  bcs @short
  jmp set_thr0a
@short:
  lda base_lo
  sec
  sbc at0
  sta thr_lo
  lda base_hi
  sbc #0
  sta thr_hi
  rts
set_thr0:
  lda s_swing
  asl a
  asl a
  asl a
  asl a
  sta at0
set_thr0a:
  lda base_lo
  clc
  adc at0
  sta thr_lo
  lda base_hi
  adc #0
  sta thr_hi
  rts

; ------------------------------------------------------------
do_step:
  lda #0
  sta d_used
  ldy a_step
  ldx a_pat
  lda rp_req               ; LIV: vuelve sobre los ultimos pasos; el tiempo real sigue corriendo por debajo
  bne @rp
  sta rp_on
  beq @go
@rp:
  cmp rp_on
  beq @in
  sta rp_on                ; empieza: grupo de N pasos que contiene al actual
  stx rp_pat
  sec
  sbc #1
  eor #$FF
  and a_step
  sta rp_start
@in:
  ldx rp_on
  dex
  stx at0
  tya
  sec
  sbc rp_start
  and at0
  clc
  adc rp_start
  ldx rp_pat
  cmp s_plen,x             ; patrones cortos
  bcc @ok
  lda rp_start
@ok:
  tay
@go:
  sty vis_step
  stx vis_pat
  lda pat_lo,x
  sta aptr
  lda pat_hi,x
  sta aptr+1
  lda pat2_lo,x
  sta xptr
  lda pat2_hi,x
  sta xptr+1
  lda a_pos
  sta vis_pos
  ldy vis_step
  ; baterias
  lda mute_d
  eor #$FF
  and (aptr),y
  beq @nodr
  inc g_trig               ; para el juego
  pha
  tya
  ora #16
  tay
  lda (aptr),y
  sta at1
  pla
  jsr drum_hit
@nodr:
  ldy vis_step             ; segunda pagina. No cuenta para los juegos: ya caen botellas con la primera
  lda mute_x
  eor #$FF
  and (xptr),y
  beq @nox
  pha
  tya
  ora #16
  tay
  lda (xptr),y
  sta at1
  pla
  jsr drum_x
@nox:
  ; melodia
  ldx #2
@m:
  lda bits,x
  and mute_m
  bne @mn
  lda voff,x
  clc
  adc vis_step
  tay
  lda (aptr),y
  sta at_note
  tya
  clc
  adc #16
  tay
  lda (aptr),y
  sta at_inst
  tya
  clc
  adc #16
  tay
  lda (aptr),y
  sta at_par
  lda #0
  sta v_gate,x
  jsr trig
@mn:
  dex
  bpl @m
  ; avanzar
  inc a_step
  ldx a_pat
  lda a_step
  cmp s_plen,x
  bcc @x
  lda #0
  sta a_step
  lda play
  cmp #2
  beq @song
  lda cur_pat              ; el patron elegido entra al terminar el actual
  sta a_pat
@x:
  rts
@song:
  ldx a_pos
  inx
  cpx s_len
  bcc @sp
  ldx #0
@sp:
  stx a_pos
  lda s_order,x
  sta a_pat
  rts

; ------------------------------------------------------------
; Prueba de un sonido con el secuenciador parado
do_preview:
  ldx pv_req
  bmi @x
  lda #$FF
  sta pv_req
  lda #0
  sta d_used
  cpx #LANE2
  bcs @px
  cpx #8
  bcs @mel
  lda #$FF
  sta at1
  lda bits,x
  jmp drum_hit
@px:
  lda #$FF
  sta at1
  lda bits-LANE2,x
  jmp drum_x
@mel:
  txa
  sec
  sbc #8
  tax
  lda pv_note
  sta at_note
  lda pv_inst
  sta at_inst
  lda pv_par
  sta at_par
  lda #24
  sta v_gate,x
  jmp trig
@x:
  rts

; ------------------------------------------------------------
; A = mascara de filas, at1 = mascara de acentos
drum_hit:
  sta at0
  lda rmode                ; en la carrera el DMC no se usa: SMPL suena con noise y triangle
  beq @dm
  lda at0
  bpl @dm
  and #$7F
  ora #1
  ldx at1
  bpl @ds
  eor #3                   ; con acento era el snare
@ds:
  sta at0
  lda at1
  ora #3
  sta at1
@dm:
  lda s_mix+1              ; snare en volumen 0: tampoco suena su golpe de triangle
  cmp #15
  bne @sn
  lda at0
  and #$FD
  sta at0
@sn:
  lda at0
  ; leds
  ldx #7
@ld:
  asl a
  bcc @l1
  pha
  lda #6
  sta led,x
  pla
@l1:
  dex
  bpl @ld
  ; noise: gana la primera fila de la lista que tenga ruido
  ldx #0
@n:
  lda nz_bit,x
  and at0
  beq @nn
  ldy nz_off,x
  lda s_drum+1,y
  bne @nf
@nn:
  inx
  cpx #7
  bcc @n
  jmp @tri
@nf:
  lda nz_use,x             ; snare, clap, perc y tom ocupan el ruido; un hat le deja lugar solo al crash
  sta d_used
  beq @wk
  bpl @take
@wk:
  jsr ringing              ; hats y click del kick no cortan un crash recien golpeado
  bcs @tri
@take:
  lda nz_lane,x
  sta n_lane
  lda nz_bit,x
  and at0
  and at1
  jsr n_start
@tri:
  ldx #0
@t:
  lda tr_bit,x
  and at0
  beq @tn
  ldy tr_off,x
  lda s_drum+5,y
  bne @tf
@tn:
  inx
  cpx #7
  bcc @t
  bcs @dmc
@tf:
  lda tr_lane,x
  sta t_lane
  lda d_used
  ora #2
  sta d_used
  jsr t_start
@dmc:
  lda at0
  bpl @x
  ldy #0                   ; un sample para el paso y otro para el acento
  lda at1
  bpl @k
  iny
@k:
  ldx s_drum+57,y
  lda #$0F
  sta $4015
  lda #64                  ; por si el golpe anterior quedo cortado: el nivel no deriva
  sta $4011
  lda dmc_rate,x
  clc
  adc s_drum+62            ; afinacion: 8 = la suya
  sec
  sbc #8
  bcs @r0
  lda #0
@r0:
  cmp #16
  bcc @r1
  lda #15
@r1:
  sta $4010
  lda dmc_addr,x
  sta $4012
  lda dmc_len,x
  sta $4013
  lda #$1F
  sta $4015
  lda #8
  sta dmc_t
@x:
  rts

; Empieza el ruido de la fila con parametros en s_drum+Y. A = 0: sin acento. Conserva X
n_start:
  cmp #1
  lda #3
  bcc @st
  lda #0
@st:
  sta n_att
  stx at_note
  ldx s_drum+1,y
  lda nmac_lo,x
  sta nptr
  lda nmac_hi,x
  sta nptr+1
  lda s_drum+2,y
  sta n_col
  ldx s_drum+3,y
  lda len_rate,x
  sta n_rate
  lda s_drum+4,y
  asl a
  asl a
  asl a
  asl a
  sta n_lvl
  lda #0
  sta n_pos
  sta n_acc
  lda #1
  sta n_on
  ldx at_note
  rts

; Lo mismo con el triangle
t_start:
  stx at_note
  ldx s_drum+5,y
  lda tmac_lo,x
  sta tptr
  lda tmac_hi,x
  sta tptr+1
  ldx s_drum+6,y
  lda pitch_mul,x
  sta t_mul
  ldx s_drum+7,y
  lda len_rate,x
  sta t_rate
  lda #0
  sta t_pos
  sta t_acc
  lda #1
  sta t_on
  ldx at_note
  rts

; C = 1 si todavia suena fuerte un crash. Conserva X e Y
ringing:
  lda n_on
  beq @no
  lda n_lane
  cmp #LANE2+5
  bne @no
  lda n_pos
  cmp #28                  ; 14 cuadros
  bcs @no
  sec
  rts
@no:
  clc
  rts

; Segunda pagina: A = mascara de filas, at1 = acentos. Cada golpe toma el ruido y el triangle si quedaron libres
drum_x:
  sta at0
  ldx #0
@l:
  lda x_bit,x
  and at0
  beq @next
  ldy x_lane,x
  lda #6
  sta led,y
  ldy x_off,x
  lda s_drum+1,y           ; ruido
  beq @tone
  lda d_used
  cpx #0                   ; el crash va primero y le gana a un hat
  beq @cr
  and #$81
  bne @tone
  jsr ringing
  bcs @tone
  bcc @nz
@cr:
  and #1
  bne @tone
@nz:
  lda x_lane,x
  sta n_lane
  lda d_used
  ora #1
  sta d_used
  lda x_bit,x
  and at1
  jsr n_start
@tone:
  lda s_drum+5,y
  beq @next
  lda d_used
  and #2
  bne @next
  lda d_used
  ora #2
  sta d_used
  lda x_lane,x
  sta t_lane
  jsr t_start
@next:
  inx
  cpx #8
  bne @l
  rts

; ------------------------------------------------------------
; Dispara la voz X con at_note / at_inst / at_par
trig:
  lda at_inst
  lsr a
  lsr a
  lsr a
  lsr a
  sta at0                  ; efecto
  cmp #FX_PRB
  bne @np
  jsr random
  and #$0F
  sta at1
  lda at_par
  and #$0F
  cmp at1
  bcs @np
  rts                      ; no salio en el sorteo
@np:
  lda at_note
  bne @has
  lda at0                  ; solo efecto
  beq @x
  sta v_fx,x
  lda at_par
  sta v_par,x
  lda at0
  cmp #FX_DTY
  bne @x
  lda at_par
  and #3
  sta v_duty,x
@x:
  rts
@has:
  cmp #1
  bne @note
  lda v_stage,x
  beq @x
  lda #3
  sta v_stage,x
  rts
@note:
  sec
  sbc #2
  sta at1
  lda #6
  sta led+8,x
  inc g_trig
  lda at0
  cmp #FX_RND
  bne @nr
  lda at_par               ; nota al azar en la escala pentatonica menor
  and #7
  sta at_note
@rl:
  jsr random
  and #7
  cmp at_note
  beq @rok
  bcs @rl
@rok:
  tay
  lda penta,y
  clc
  adc at1
  cmp #60
  bcc @rk
  sbc #12
@rk:
  sta at1
@nr:
  lda at1
  sta v_note,x
  lda at_inst
  and #15
  asl a
  asl a
  asl a
  sta v_inst,x
  tay
  lda at_par
  sta v_par,x
  lda at0
  sta v_fx,x
  cmp #FX_DTY
  bne @d
  lda at_par
  and #3
  jmp @ds
@d:
  lda s_inst+4,y
@ds:
  sta v_duty,x
  lda at0
  cmp #FX_SLD
  bne @hard
  lda v_stage,x            ; slide: si ya suena, no reinicia la envolvente
  beq @hard
  cmp #3
  bne @x2
@hard:
  ldy v_note,x
  lda PER_LO,y
  sta v_perl,x
  lda PER_HI,y
  sta v_perh,x
  lda #1
  sta v_stage,x
  lda #0
  sta v_lvl,x
  sta v_time,x
  sta v_rt,x
  sta v_sw,x
  sta v_vph,x
  lda #2                   ; el arpegio empieza en la nota base
  sta v_arp,x
@x2:
  rts

random:
  lda rng
  asl a
  bcc @r
  eor #$1D
@r:
  eor frame
  bne @nz
  lda #$A7
@nz:
  sta rng
  lsr a
  lsr a
  rts

; ------------------------------------------------------------
; Actualiza la voz X
voice:
  lda v_stage,x
  bne @on
  sta v_vol,x
  rts
@on:
  ldy v_inst,x
  lda v_gate,x
  beq @ng
  dec v_gate,x
  bne @ng
  lda #3
  sta v_stage,x
@ng:
  ; --- efectos de tiempo
  lda v_fx,x
  cmp #FX_CUT
  bne @nocut
  lda v_time,x
  cmp v_par,x
  bcc @nocut
  lda #3
  sta v_stage,x
@nocut:
  lda v_fx,x
  cmp #FX_RTG
  bne @nort
  lda v_par,x
  beq @nort
  inc v_rt,x
  cmp v_rt,x
  bne @nort
  lda #0
  sta v_rt,x
  lda #$FF
  sta v_lvl,x
  lda #2
  sta v_stage,x
@nort:
  inc v_time,x
  bne @tok
  dec v_time,x
@tok:
  ; --- envolvente
  lda v_stage,x
  cmp #2
  beq @dec
  bcs @rel
  lda s_inst+0,y
  tay
  lda v_lvl,x
  clc
  adc atk_rate,y
  bcs @full
  cmp #$FF
  bne @lv
@full:
  lda #2
  sta v_stage,x
  lda #$FF
@lv:
  sta v_lvl,x
  jmp @env
@dec:
  lda s_inst+2,y
  sta at0
  asl a
  asl a
  asl a
  asl a
  ora at0
  sta at0                  ; nivel de sustain
  lda s_inst+1,y
  tay
  lda v_lvl,x
  sec
  sbc dec_rate,y
  bcc @sus
  cmp at0
  bcs @lv2
@sus:
  lda at0
@lv2:
  sta v_lvl,x
  jmp @env
@rel:
  lda v_lvl,x
  sec
  sbc #$30
  bcs @lv3
  lda #0
  sta v_stage,x
@lv3:
  sta v_lvl,x
@env:
  ; volumen final = nivel * VOL
  lda v_lvl,x
  lsr a
  lsr a
  lsr a
  lsr a
  sta at0
  ldy v_inst,x
  lda s_inst+3,y
  asl a
  asl a
  asl a
  asl a
  ora at0
  tay
  lda multab,y
  sta at0
  lda s_mix+8,x            ; por el volumen del mixer
  eor #15
  asl a
  asl a
  asl a
  asl a
  ora at0
  tay
  lda multab,y
  sta v_vol,x
  ; --- barrido de duty
  ldy v_inst,x
  lda s_inst+5,y
  beq @nosw
  inc v_sw,x
  cmp v_sw,x
  bcs @nosw
  lda #0
  sta v_sw,x
  lda v_duty,x
  adc #1
  and #3
  sta v_duty,x
@nosw:
  ; --- altura
  lda v_note,x
  sta at0
  lda v_fx,x
  cmp #FX_ARP
  bne @noarp
  ldy v_arp,x
  iny
  cpy #3
  bcc @a1
  ldy #0
@a1:
  tya
  sta v_arp,x
  dey
  bmi @a0
  beq @ahi
  lda v_par,x
  and #$0F
  jmp @aadd
@ahi:
  lda v_par,x
  lsr a
  lsr a
  lsr a
  lsr a
@aadd:
  clc
  adc at0
  sta at0
@a0:
@noarp:
  ldy at0
  lda PER_LO,y
  sta tg_lo
  lda PER_HI,y
  sta tg_hi
  lda v_fx,x
  cmp #FX_SLD
  bne @setp
  jsr slide
  jmp @vib
@setp:
  lda tg_lo
  sta v_perl,x
  lda tg_hi
  sta v_perh,x
@vib:
  ldy v_inst,x
  lda s_inst+6,y
  sta at0                  ; profundidad
  lda #3
  sta at1                  ; velocidad
  lda v_fx,x
  cmp #FX_VIB
  bne @iv
  lda v_par,x
  and #$0F
  sta at0
  lda v_par,x
  lsr a
  lsr a
  lsr a
  lsr a
  sta at1
  jmp @vgo
@iv:
  lda v_time,x             ; el vibrato del instrumento entra con retardo
  cmp #12
  bcs @vgo
  lda #0
  sta at0
@vgo:
  lda at1
  asl a
  asl a
  asl a
  adc v_vph,x
  sta v_vph,x
  lsr a
  lsr a
  lsr a
  lsr a
  sta at1
  lda at0
  asl a
  asl a
  asl a
  asl a
  ora at1
  tay
  lda vibtab,y
  ldy #0
  cmp #$80
  bcc @pos
  dey
@pos:
  sty at1
  clc
  adc v_perl,x
  sta v_outl,x
  lda at1
  adc v_perh,x
  sta v_outh,x
  ldy v_inst,x             ; desafinado
  lda v_outl,x
  sec
  sbc s_inst+7,y
  sta v_outl,x
  bcs @nb
  dec v_outh,x
@nb:
  rts

; acerca el periodo de la voz X al objetivo tg, a v_par por cuadro
slide:
  lda v_perl,x
  cmp tg_lo
  lda v_perh,x
  sbc tg_hi
  bcc @up
  lda v_perl,x             ; periodo mayor que el objetivo: bajar
  sec
  sbc v_par,x
  sta v_perl,x
  lda v_perh,x
  sbc #0
  sta v_perh,x
  bcc @snap
  lda v_perl,x
  cmp tg_lo
  lda v_perh,x
  sbc tg_hi
  bcc @snap
  rts
@up:
  lda v_perl,x
  clc
  adc v_par,x
  sta v_perl,x
  lda v_perh,x
  adc #0
  sta v_perh,x
  lda v_perl,x
  cmp tg_lo
  lda v_perh,x
  sbc tg_hi
  bcs @snap
  rts
@snap:
  lda tg_lo
  sta v_perl,x
  lda tg_hi
  sta v_perh,x
  rts

; ------------------------------------------------------------
; Macros de bateria (noise). El triangle se resuelve en voices_out
drums_out:
  lda n_on
  beq @x
  ldy n_pos
  lda (nptr),y
  cmp #$FF
  beq @end
  sec
  sbc n_att
  beq @one
  bcs @v
@one:
  lda #1
@v:
  ora n_lvl                ; volumen del sonido
  tay
  lda multab,y
  sta at0                  ; volumen del mixer
  ldx n_lane
  cpx #LANE2
  bcs @m2
  lda s_mix,x
  bcc @mv
@m2:
  lda s_mix2-LANE2,x
@mv:
  eor #15
  asl a
  asl a
  asl a
  asl a
  ora at0
  tay
  lda multab,y
  sta n_vol
  ora #$30
  sta $400C
  ldy n_pos
  iny
  lda (nptr),y             ; periodo, corrido por el color
  and #$80
  sta at0
  lda (nptr),y
  and #15
  clc
  adc #8
  sec
  sbc n_col
  bcs @c0
  lda #0
@c0:
  cmp #16
  bcc @c1
  lda #15
@c1:
  ora at0
  sta $400E
  lda #$F8
  sta $400F
  dey
  lda n_acc                ; avanza segun el largo: con 8, una entrada por cuadro
  clc
  adc n_rate
@ad:
  cmp #32
  bcc @ok
  sbc #32
  tax
  iny
  iny
  lda (nptr),y
  cmp #$FF
  beq @ok
  txa
  jmp @ad
@ok:
  sta n_acc
  sty n_pos
@x:
  rts
@end:
  lda #0
  sta n_on
  lda #$30
  sta $400C
  rts

voices_out:
  ; --- triangle: la bateria le gana al bajo
  lda t_on
  beq @bass
  ldy t_pos
  iny
  lda (tptr),y
  cmp #$FF
  beq @tend
  sta at0
  dey
  lda (tptr),y
  sta at1
  lda t_mul
  cmp #64
  beq @tp
  jsr t_scale
@tp:
  ldy t_pos
  lda t_acc
  clc
  adc t_rate
@ta:
  cmp #32
  bcc @to
  sbc #32
  tax
  iny
  iny
  iny
  lda (tptr),y
  dey
  cmp #$FF
  beq @to
  txa
  jmp @ta
@to:
  sta t_acc
  sty t_pos
  lda at1
  sta $400A
  lda #$FF
  sta $4008
  lda at0
  jmp @thi
@tend:
  lda #0
  sta t_on
@bass:
  lda v_vol
  bne @bon
  lda #$80
  sta $4008
  bne @pulses
@bon:
  lda #$FF
  sta $4008
  lda v_outl
  sta $400A
  lda v_outh
@thi:
  cmp lasthi
  beq @pulses
  sta lasthi
  sta $400B
@pulses:
  ; --- pulse 1
  lda v_duty+1
  lsr a
  ror a
  ror a
  ora #$30
  ora v_vol+1
  sta $4000
  lda v_outl+1
  sta $4002
  lda v_outh+1
  cmp lasthi+1
  beq @p2
  sta lasthi+1
  sta $4003
@p2:
  lda v_duty+2
  lsr a
  ror a
  ror a
  ora #$30
  ora v_vol+2
  sta $4004
  lda v_outl+2
  sta $4006
  lda v_outh+2
  cmp lasthi+2
  beq @x
  sta lasthi+2
  sta $4007
@x:
  rts

; at0:at1 (periodo, parte alta y baja) x A / 64, hasta 2047
t_scale:
  sta at_par
  lda #0
  sta tg_lo
  sta tg_hi
  sta at_inst
  ldx #8
@l:
  asl tg_lo
  rol tg_hi
  rol at_inst
  asl at_par
  bcc @n
  lda tg_lo
  clc
  adc at1
  sta tg_lo
  lda tg_hi
  adc at0
  sta tg_hi
  bcc @n
  inc at_inst
@n:
  dex
  bne @l
  ldx #2                   ; x 4: el resultado queda en los dos bytes de arriba
@s:
  asl tg_lo
  rol tg_hi
  rol at_inst
  dex
  bne @s
  lda at_inst
  cmp #8
  bcc @ok
  lda #$FF
  sta tg_hi
  lda #7
@ok:
  sta at0
  lda tg_hi
  sta at1
  rts
