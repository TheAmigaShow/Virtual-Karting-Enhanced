"""Palette-specific aligned 32-pixel stores, with constant output planes folded."""
from pathlib import Path
from sympy import symbols,SOPform,And,Or,Not,true,false
R=Path(__file__).resolve().parents[1]
hud=(R/'build/integration-hud-lut.bin').read_bytes();kart=(R/'build/integration-cockpit-lut.bin').read_bytes()
lines=['; Generated exact aligned stores. a1=plane3, d7=opaque mask; d0-d3 source.', '        section code,code','planar_fast_hud_maps:']
lines+=['        dc.l planar_store_hud'+str(i) for i in range(8)]
for name,lut,n in [(f'hud{i}',hud[i*16:i*16+16],2) for i in range(8)]+[('kart',kart,4)]:
 lines += ['planar_store_'+name+':'];variables=symbols('p0:'+str(n))
 for bit in range(8):
  terms=[[int(bool(c&(1<<j))) for j in range(n)] for c in range(1,1<<n) if lut[c]&(1<<bit)]
  expr=SOPform(variables,terms,[[0]*n]);dest=f'{(bit-3)*8000}(a1)'
  if expr==false:
   lines+=['        move.l planar_keep,d4',f'        and.l d4,{dest}'];continue
  if expr==true:
   lines += [f'        or.l d7,{dest}'];continue
  ors=expr.args if isinstance(expr,Or) else [expr]
  for k,term in enumerate(ors):
   ands=term.args if isinstance(term,And) else [term];reg='d4' if k==0 else 'd5'
   for j,literal in enumerate(ands):
    neg=isinstance(literal,Not);v=literal.args[0] if neg else literal;source='d'+str(variables.index(v))
    if neg:
     if j==0:lines += [f'        move.l {source},{reg}',f'        not.l {reg}']
     else:lines += [f'        move.l {source},d6','        not.l d6',f'        and.l d6,{reg}']
    else:lines += [f'        {"move" if j==0 else "and"}.l {source},{reg}']
   if k:lines+=['        or.l d5,d4']
  lines += ['        and.l d7,d4',f'        move.l {dest},d5','        and.l planar_keep,d5','        or.l d4,d5',f'        move.l d5,{dest}']
 lines+=['        rts']
(R/'prototype/planar_stores.s').write_text('\n'.join(lines)+'\n')
