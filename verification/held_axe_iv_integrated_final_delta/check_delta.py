from pathlib import Path
import collections as C,json,hashlib
D=Path(__file__).parent.resolve()
read=lambda p: json.loads(p.read_text())
summ={x['name']:x for x in read(D/'audit5_summary.json')}
pairs=read(D/'audit5_comparisons.json')
arch=D.parent/'core/intwork/scans3'
cnt=C.Counter(); witnesses=[]; ws=C.Counter(); scratch=C.Counter(); table=C.Counter(); phase=C.Counter(); archive_match=[]; ui={}; guard=C.Counter()
def rows(n,dir=D/'scans3'):return read(dir/f'{n}.rows.json')
def gs(n):
    return [','.join(l.strip().split(',')[:1]+l.strip().split(',')[2:]) if l.startswith('SAFE_HOLE,') else l.strip() for l in (D/'scans3'/f'{n}.csv').open() if l.startswith(('SAFE_HOLE,','SAFE_FORBIDDEN_READ'))]
for n in summ:
    archived=rows(n,arch); actual=rows(n)
    assert archived==actual,(n,'archived rows/meta/fixtures mismatch')
    archive_match.append(n)
for x in pairs:
    a,b=summ[x['ref']],summ[x['test']];n=x['test'];ref=x['ref']
    assert not x['ramdiff'] and not (set(x['visiblediff'])-{'a4','a5'}),n
    assert all(x[k] for k in ['pixel_match','p1_match','audio_values_match','input_match','readbacks_match']),n
    assert not x['pcm_aligned_diff'] and not x['pcm_global_diff'] and not x['pcm_length_mismatch'] and set(map(int,x['phase']))<={0},n
    assert a['guard']==b['guard'] and gs(n)==gs(ref) and a['stack']==b['stack'],n
    if n.endswith('_nobus'):continue
    assert b['entries']==a['entries'] and b['max_vb']<=2600 and b['max_os']<=2150 and b['stack']<=11 and not b['neg'] and b['visible_intervals']==b['mature'],n
    cnt.update(frames=b['frames'],mature=b['mature'],audio_events=x['audio_events'],pcm_samples=x['pcm_aligned_samples'],rom_reads=b['bus'][0],hotspots=b['bus'][1],fixture_readbacks=len(rows(n)['readbacks']),pairs=1)
    scratch.update(x['visiblediff']); guard.update(b['guard'])
    ar,br=rows(ref)['rows'],rows(n)['rows']
    for old,new in zip(ar[3:],br[3:]):
        assert old['lines']==new['lines']==262
        assert len(new['poll'])==2 and all(t[3]&128==0 for t in new['poll'])
        v0,v1=old['poll'][0][1],new['poll'][0][1]
        delta=v1-v0; ws[delta]+=1
        assert delta in (-38,0)
        if delta==0:assert new['visible'] is None or bytes.fromhex(new['visible'])[65]>=72
        assert old['poll'][1][1]==new['poll'][1][1]
        assert [q[-1] for q in old['resume']]==[q[-1] for q in new['resume']]
        if v0>2600:
            w={'case':n,'frame':old['i'],'III':v0,'IV':v1,'overscan':new['poll'][1][1],'margin':2600-v1,'timer_poll':new['poll'][0]}
            for label,r in [('III',old),('IV',new)]:
                poll=r['poll'][0]
                w[label+'_start']=poll[0]-poll[1]; w[label+'_poll']=poll[0]
                w[label+'_last_pre_poll_wsync']=next(q for q in reversed(r['resume']) if q[-1]<=poll[0])
            witnesses.append(w)
    fp=D/'scans3'/f'{n}.bus4.csv'
    if fp.exists():
        aa=(D/'scans3'/f'{ref}.bus4.csv').read_text().splitlines();bb=fp.read_text().splitlines()
        assert len(aa)==len(bb)
        for l,k in zip(aa,bb):
            p,q=l.split(','),k.split(',')
            if q[0]=='SUMMARY':
                table.update(dict(zip(['entries','closed','stale','table','idxbad','dummy','unexpected','active'],map(int,q[1:]))));continue
            assert p[:4]==q[:4] and len(p)==len(q),(n,p,q)
            cnt['tia_frames']+=1
            for t,u in zip(p[4:],q[4:]):phase[int(u)-int(t)]+=1
    if n.endswith('_ui'):
        mode=n.split('_')[1];off=(0xf1 if mode=='normal' else 0xf3)-128
        rr=[bytes.fromhex(t['ram']) for t in br]
        rec=rr[-1][off]; assert rec==(6 if mode=='normal' else 5)
        first=next(i+1 for i,r in enumerate(rr) if r[off]);restarted=next(i+1 for i,r in enumerate(rr) if r[65]==0 and i+1>first)
        tape=(D/'tapes'/f'ui_{mode}.bin').read_bytes(); sw=C.Counter(v for k,v in zip(tape[::2],tape[1::2]) if k==83)
        assert any(not k&1 for k in sw) and any(not k&2 for k in sw)
        ui[mode]=dict(record=rec,first_record=first,live_again=restarted,switch_values=dict(sw))
assert len(witnesses)==7 and C.Counter((w['III'],w['IV']) for w in witnesses)=={(2621,2583):5,(2629,2591):2}
assert table['entries']==table['closed']==table['dummy'] and table['table']==5*table['entries'] and not any(table[k] for k in ['stale','idxbad','unexpected','active'])
assert phase=={-12:table['entries']}
iv=[s for n,s in summ.items() if n.startswith('integrated_')]
report=dict(total_runs=len(summ),total_frames=sum(s['frames'] for s in summ.values()),integrated=dict(cnt),vb_max=max(s['max_vb'] for s in iv),os_max=max(s['max_os'] for s in iv),natural_vb_max=max(s['max_vb'] for s in iv if not s['fixture']),natural_os_max=max(s['max_os'] for s in iv if not s['fixture']),stack_sample_max=max(s['stack'] for s in iv),post_ram_bytes=cnt['frames']*117,pcm_diffs=0,vblank_delta=dict(ws),witnesses=witnesses,visible_scratch=dict(scratch),guard_count=dict(guard),table_checks=dict(table),vdel_phase=dict(phase),archived_exact_replays=len(archive_match),ui=ui)
(D.parent/'evidence/delta_results.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
