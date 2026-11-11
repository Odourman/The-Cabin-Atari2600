"""Standalone data diagram in actor-anchor space, not a game image edit."""
from t1b_model import *
g=Grid('hybrid4x8');A=(12,5);B=(13,5);ra=forbidden(g.rects[A]);rb=forbidden(g.rects[B]);S=rb-ra;U=bypass(g.rects[B],0);local_certificate(g,0,A,B,0)
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 600"><rect width="640" height="600" fill="white"/><text x="15" y="24" font-size="17">T1B: anchor-space bypass for one rightward extension</text>']
for y in range(73,96):
 for x in range(68,86):
  p=x,y;color='#555555' if p in ra else '#d4812d' if p in S else '#18864b' if p in U else '#f5f5f5';sx=35+(x-68)*20;sy=60+(y-73)*20
  parts.append(f'<rect x="{sx}" y="{sy}" width="19" height="19" fill="{color}"/>')
for y in range(74,96,4):parts.append(f'<text x="4" y="{74+(y-73)*20}" font-size="11">{y}</text>')
parts+=['<text x="15" y="550" font-size="14">Gray: parent obstacle. Orange: new blocked slab S. Green: free U.</text>','<text x="15" y="575" font-size="13">Each square is an 8x12 body anchor, not a vine pixel or ROM tile.</text></svg>'];(OUT/'bypass_certificate.svg').write_text(''.join(parts))
print('bypass_certificate.svg created from checked S/U sets.')
