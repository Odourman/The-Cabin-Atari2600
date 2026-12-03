import pathlib,sys,json,collections
P=pathlib.Path
W={"B":"40c0142747c2028401010000302a050500000000004118020000000000000001000026000df9000000000000000000000000000000000000000000000000000001000c3b3b0505323224240000010199997ffe0000010100000000000000030300000000000000000000000000000000000000004000000000000000daf00202","C":"40c0142747c2028401010000302a05050000000000d717020000000000000001000026000df9000000000000000000000000000000000000000000000000000001000c3b3b05052424242400000101c9f97ffe0000020100000000000000020100000000000000000000000000000000000000004000000000000000daf00202"}
W.update({"Bclock":"40c0142747c2028401010000302a050500000000004118020000000000000001000026000df9000000000000000000000000000000000000000000000000000001000c38380505323224240000010199997ffe0000010100000000000000030300000000000000000000000000000000000000004000000000000000daf00202","Cclock":"40c0142747c2028401010000302a05050000000000d717020000000000000001000026000df9000000000000000000000000000000000000000000000000000001000c383705052424242400000101c9f97ffe0000020100000000000000020100000000000000000000000000000000000000004000000000000000daf00202"})
# repeat both witness states on each ROM, plus ordinary idle/game-over/reset not part of this fixture test.
if sys.argv[1]=='make':
 d=P('fixtures');d.mkdir(exist_ok=True)
 rows=[];data=[]
 for name,raw in W.items():
  b=bytes.fromhex(raw);assert len(b)==128
  for i in range(24):data.append(b[:117]);rows.append({'frame':10+len(data),'witness':name,'ram':b[:117].hex()})
 (d/'fixture-ram.bin').write_bytes(b''.join(data));(d/'fixtures.json').write_text(json.dumps(rows,indent=2));(d/'count').write_text(str(len(rows)))
else:
 d=P(sys.argv[2]);rows=json.loads(P('fixtures/fixtures.json').read_text());want={x['frame']:x for x in rows};reports=[];pending=[];all_frames=[]
 for l in (d/'tia.log').read_text().splitlines():
  if l.startswith('HEALTH_TIMINT,'):
   _,cyc,age,divider,val=l.split(',');pending.append([int(cyc),int(age),int(divider),int(val)])
  if l.startswith('CABIN_FRAME,'):
   _,n,sc,h=l.split(',');n=int(n);sc=int(sc);r=bytes.fromhex(h);all_frames.append([n,sc])
   if n in want:
    # First poll after each write, detect discontinuity in timer age.
    groups=[]
    for e in pending:
     if not groups or e[1]<groups[-1][-1][1]:groups.append([])
     groups[-1].append(e)
    reports.append(dict(frame=n,witness=want[n]['witness'],scanlines=sc,input=r[0xee-128],tick=r[0x96-128],dead=r[0xc1-128],hp=list(r[0xc5-128:0xc7-128]),first_timer_polls=[g[0] for g in groups],last_timer_polls=[g[-1] for g in groups]))
   pending=[]
 result={'reports':reports,'all_non262':[x for x in all_frames if x[1]!=262],'frames':len(all_frames),'note':'Native diagnostic RAM injection, held FIRE; frame boundary to first poll grouped by age reset; startup retained; distinguish frame raster vs post-frame timing.'}
 (d/'health-timing.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result,indent=2))
 assert len(reports)==24*len(W)
