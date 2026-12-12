import re, json, gzip, collections, pathlib, hashlib, csv, sys
D=pathlib.Path(__file__).resolve().parent.parent/'ver'; O=pathlib.Path(__file__).resolve().parent
rom=(D/'src/mask/build/TheCabin_NTSC_F6.bin').read_bytes(); assert hashlib.sha256(rom).hexdigest()=='d9e319a658443ad9b4e2cda86fb0582dd7913fc228611e0c884bc1b987ada9a1'
L={};
for b in range(4):
 for l in (D/f'src/mask/build/bank{b}.lst').read_text().splitlines():
  m=re.match(r'^\s*\d+\s+([0-9a-f]{4})\s+((?:[0-9a-f]{2} ){0,2}[0-9a-f]{2})\s+([a-z]{3})\s*(.*?)\s*$',l)
  if m and m[3] in 'lda ldx ldy sta stx sty adc sbc cmp cpx cpy and ora eor asl lsr rol ror bit inc dec inx iny dex dey tax txa tay tya clc sec cld sei cli clv bcc bcs beq bne bpl bmi bvc bvs jmp jsr rts pha pla php plp nop txs tsx'.split():
   p=int(m[1],16);code=bytes.fromhex(m[2]);assert rom[b*4096+(p&4095):b*4096+(p&4095)+len(code)]==code,(b,p,l);L[b,p]=(code,m[3],m[4])
BR={'bcc','bcs','beq','bne','bpl','bmi','bvc','bvs'}
C=collections.Counter();details=collections.Counter();per={};errors=[];known=collections.Counter();P2=collections.Counter();stack=collections.Counter();gates=collections.Counter();physical_ranges=collections.Counter();unexpected_gates=[]
new='--new' in sys.argv
paths=sorted(p for p in (D/'runs').glob('*/tia.log.gz') if ((p.parent.name.startswith('closure_') and (p.parent/'complete.marker').exists()) if new else p.parent.name.startswith(('mask','exact_mask','control_mask','verifygame_C'))))
# No guessing of instruction lengths: exact listing and ROM bytes. For indexed absolute reads
# use all C1 cycles for an instruction, so dt4 with dt5 is a dummy, not a functional value.
for p in paths:
 c=collections.Counter();group=[];last=None;prevbus=None;rawsafe=0;paired=0;stmem={};seen_reset=False
 def flush():
  if not group:return
  dts={x[2] for x in group}
  for cy,start,dt,b,pc,ad,val,nb,flag in group:
   assert b==nb and cy-start==dt and val==rom[b*4096+(ad&4095)],(p,group)
   code,mn,arg=L[b,pc];n=len(code);cls=None
   if dt<=n and ad==(pc+dt-1)&65535:cls='opcode' if dt==1 else 'operand'
   elif mn in BR:
    nxt=pc+2;dest=(nxt+int.from_bytes(code[1:],'little',signed=True))&65535
    if dt==3 and ad==nxt:cls='branch_discard'
    elif dt==4 and nxt>>8!=dest>>8 and ad==((nxt&0xff00)|(dest&255)):cls='branch_page_discard'
   elif n==1 and mn in ('clc','sec','iny','dey','inx','dex','tax','txa','tay','tya','nop','asl','lsr','rol','ror','clv') and dt==2 and ad==pc+1:cls='implied_discard'
   elif n==3 and arg.split(';')[0].strip().lower().endswith((',x',',y')) and mn in ('lda','ldx','ldy','adc','sbc','cmp','and','ora','eor'):
    base=int.from_bytes(code[1:],'little')
    if dt==5 and base<=ad<=base+255 and base>>8!=ad>>8:cls='indexed_functional_cross'
    elif dt==4:
     # old SpanHi dummy is confirmed by RR_WATCH and full-bus flag; final effective address outside marked hole
     if b==1 and pc in (0xf085,0xf0ae) and 0xf500<=ad<=0xf53b:cls='indexed_page_discard'
     elif 5 in dts:
      final=next(t[5] for t in group if t[2]==5)
      assert ad==((base&0xff00)|(final&255)) and base<=final<=base+255
      cls='indexed_page_discard'
     elif base<=ad<=base+255 and base>>8==ad>>8:cls='indexed_functional'
   elif n==3 and mn in ('lda','ldx','ldy','adc','sbc','cmp','and','ora','eor','bit') and dt==4 and ad==int.from_bytes(code[1:],'little'):cls='absolute_functional'
   if cls is None:errors.append((p.parent.name,cy,b,hex(pc),hex(ad),dt,code.hex(),mn,arg));cls='unclassified'
   if flag is not None:
    expected=2048 if cls in ('opcode','operand') else 8 if 'functional' in cls else 0
    if flag!=expected:errors.append(('FLAG',p.parent.name,cy,b,hex(pc),hex(ad),cls,flag,expected))
    known[cls]+=1
   c[cls]+=1;details[b,pc,ad,dt,cls,mn,arg]+=1
  group.clear()
 for l in gzip.open(p,'rt'):
  if l.startswith('P2_BUS_'):
   q=l.strip().split(',');tag=q[0];cy,start,b,nb,fl,xx,yy,sp=map(int,[q[1],q[2],q[3],q[7],q[8],q[9],q[10],q[13]]);pc,ad,val=map(lambda x:int(x,16),q[4:7]);prevbus=(cy,b,pc,ad,val,nb,fl) if tag=='P2_BUS_R' else None
   P2[tag]+=1
   if tag=='P2_BUS_R' and b!=nb:
    gates[b,nb,pc,ad]+=1
    if not (0xfff6<=ad<=0xfff9 and nb==ad-0xfff6 and L.get((b,pc),(b'',))[0]==bytes([0xad,ad&255,ad>>8])):unexpected_gates.append((p.parent.name,cy,b,nb,pc,ad))
   if 0x1000<=ad&0x1fff and tag=='P2_BUS_R' and b==nb and not 0x1ff6<=ad&0x1fff<=0x1ff9:
    assert val==rom[b*4096+(ad&4095)]
   if 0x1f5<=ad<=0x1ff:
    op=L.get((b,pc),(b'\0',))[0][0]
    if tag=='P2_BUS_W':
     stack['writes']+=1;stmem[ad]=val
     if op not in (0x20,0x48,0x08):errors.append(('stack unexpected write',p.parent.name,cy,b,pc,ad,val,op))
    elif fl==8:
     stack['functional_reads']+=1
     if stmem.get(ad)!=val:errors.append(('stack mismatch',p.parent.name,cy,b,pc,ad,val,stmem.get(ad)))
     if op not in (0x60,0x68,0x28):errors.append(('stack unexpected read',p.parent.name,cy,b,pc,ad,val,op))
    elif fl==0:stack['discarded_reads']+=1
    else:stack['other_reads']+=1
   continue
  if l.startswith('C1_BUS_CYCLE,'):
   q=l.strip().split(',');cy,start,dt,b=map(int,q[1:5]);pc,ad,val=map(lambda x:int(x,16),q[5:8]);nb=int(q[8]);k=(start,b,pc)
   if k!=last:flush();last=k
   fl=None
   if prevbus is not None and prevbus[:6]==(cy,b,pc,ad,val,nb):fl=prevbus[-1];paired+=1
   group.append((cy,start,dt,b,pc,ad,val,nb,fl))
  elif l.startswith('SAFE_HOLE,'):
   q=l.strip().split(',');assert group and (int(q[1]),int(q[4]),int(q[5],16),int(q[2],16),int(q[3],16))==(group[-1][0],group[-1][3],group[-1][4],group[-1][5],group[-1][6]);rawsafe+=1
 flush();assert sum(c.values())==rawsafe;C.update(c);per[p.parent.name]={'flags':rawsafe,'matched_bus':paired,'classes':dict(c)}
 print(p.parent.name,rawsafe,dict(c),flush=True)
with (O/('new_safe_hole_sites.csv' if new else 'safe_hole_sites.csv')).open('w') as f:
 w=csv.writer(f);w.writerow(['bank','pc','address','cycle','class','instruction','operand','count']);w.writerows((b,f'{pc:04x}',f'{ad:04x}',dt,cl,mn,arg,n) for (b,pc,ad,dt,cl,mn,arg),n in sorted(details.items()))
result={'total':sum(C.values()),'classes':dict(C),'bus_crosscheck':dict(known),'per_lane':per,'bus_events':dict(P2),'stack':dict(stack),'gate_transitions':{f'{b}>{nb}:{pc:04x}/{ad:04x}':n for (b,nb,pc,ad),n in gates.items()},'unexpected_gates':unexpected_gates,'errors':errors,'listing_instructions':len(L)}
(O/('new_bus_results.json' if new else 'bus_results.json')).write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='per_lane'})
