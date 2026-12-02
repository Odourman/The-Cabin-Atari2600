"""Run assembled music tail at each time phase; preserve original gameplay bytes."""
from pathlib import Path
import hashlib,json,sys,collections
a,b=[Path(p).read_bytes() for p in sys.argv[1:]]
assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=="083debdbd22d01986bdb9d99ce569a12f64cd59bdf3b844490dc8e64a32f7b6d"
assert a[:12288]==b[:12288]
p=Path(__file__).with_name('directed.py')
ns={'__file__':str(p.resolve())}
exec(p.read_text().split('# All length classes, persistent damage, reset and hit-only sound.')[0],ns)
M=ns['Mem']; S=ns['S']; counts=collections.Counter();maxcyc=0
# Existing routines and result code retain their exact addresses and bytes.
music=S[3]['MusicTail']-0xf000
end=S[3]['MusicBankEnd']-0xf000
diff=[i for i,(x,y) in enumerate(zip(a[12288:12288+music],b[12288:12288+music])) if x!=y]
assert all(S[3]['GameEnd']-0xf000 <= i < S[3]['GameEnd']-0xf000+3 for i in diff),diff
assert a[12288+end:]==b[12288+end:]
for mins,secs in [(0,0),(0,29),(0,30),(0,59),(1,0),(1,59),(2,0),(3,59),(4,0),(7,59),(8,0),(99,59)]:
    period=72 if mins==0 and secs<30 else 60 if mins==0 else 48 if mins<2 else 40 if mins<4 else 33 if mins<8 else 28
    for frame in range(60):
        m=M();m.set('MinBin',mins);m.set('SecBin',secs);m.set('FrameCnt',frame)
        before=bytes(m.m[0x80:0xf5])
        c=m.phase('MusicTail',3,'WaitOver',3);maxcyc=max(maxcyc,c)
        phase=(secs*60+frame)%period;volume=2 if phase<9 else 0
        assert m.m[0x19]==volume,(mins,secs,frame,m.m[0x19],volume)
        if volume:assert (m.m[0x15],m.m[0x17])==[(6,6),(12,29),(12,23),(6,6)][secs&3]
        assert all(x==y or i==S[3]['Tmp']-0x80 for i,(x,y) in enumerate(zip(before,m.m[0x80:0xf5])))
        counts['phase_cases']+=1;counts['pulse_frames']+=bool(volume)
        for field in ('Dead','Swing','SndA'):
            q=M();q.set('MinBin',mins);q.set('SecBin',secs);q.set('FrameCnt',frame);q.set(field,1);q.m[0x19]=6 if field=='SndA' else 0
            c=q.phase('MusicTail',3,'WaitOver',3);assert q.m[0x19]==(6 if field=='SndA' else 0);counts['sfx_death_gate_cases']+=1
out=dict(counts,max_music_tail_cycles=maxcyc,added_rom_bytes=end-music,added_ram_bytes=0,sha256=hashlib.sha256(b).hexdigest(),changed_pre_music_offsets=diff)
Path('music-b-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
