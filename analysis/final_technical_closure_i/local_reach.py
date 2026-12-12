import model as m,json,collections
D=m.D;S=m.S[3];rows=json.load(open(D/'targeted_results.json'))['selected'];out=[]
# Correct known invalid door/speed conditions and generate one actual full-frame predecessor.
for i,q in enumerate(rows[:6]):
 for mode in ('normal','expert'):
  b=bytearray.fromhex(q['raw']);b[116]=64 if mode=='expert' else 0;b[79:81]=bytes([223,223]);
  if b[12]<3 and 32<=b[13]<57:b[77]=0
  if b[12]>=94 and 32<=b[13]<57:b[78]=0
  c=m.CPU();direct=c.full(b,255,127 if mode=='expert' else 63,12)
  pre=bytearray(b);pre[22]=(b[22]-1)%256;pre[68]=58;pre[110]=140;pre[81:83]=bytes([32,32]);pre[8:10]=bytes([2,1]);pre[93]=0;pre[94:96]=b'\0\0';pre[19]=0;pre[56]=128;pre[111]=0
  # even pre Tick grows upper, no grow at Timer=2. Avoid incidental release of existing attack.
  joy=[7,11,13,14,5,6,9,10][b[23]]*16+15
  c=m.CPU();x=c.full(pre,joy,127 if mode=='expert' else 63,12);succ=bytes(c.mem[128:256]);c2=m.CPU();y=c2.full(succ,255,127 if mode=='expert' else 63,12);post=bytes(c2.mem[128:256]);diff=[j for j in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,19,21,22,23,56,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,93,94,95,110,111,116] if b[j]!=succ[j]]
  rec=dict(i=i,mode=mode,original=q['vb'],direct=direct,pre=pre.hex(),succ=succ.hex(),post=post.hex(),first=x,second=y,joy=joy,diff=diff,dead=post[65],cut=(post[24]-succ[24])&255);out.append(rec);print(i,mode,'direct',direct[:2],'pre',x[:2],'succ',y[:2],'diff',diff,'dead',post[65],'cut',rec['cut'])
(D/'local_reach.json').write_text(json.dumps(out,indent=2))
for mode in ('normal','expert'):
 q=max((q for q in out if q['mode']==mode and q['cut']==1),key=lambda q:q['second'][0]);print('SELECT',mode,q['i'],q['second']);(D/f'predecessor_{mode}.bin').write_bytes(bytes.fromhex(q['pre'])[:117]);(D/f'predecessor_{mode}.tape').write_bytes(bytes([q['joy']>>4,1])*60)
