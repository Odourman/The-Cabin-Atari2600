"""Read-only native raster audit: actual CPU halt completion and work until next WSYNC."""
from pathlib import Path
import sys,gzip,json,collections,hashlib
def body_error(previous,write,resume,h):
    errors=[]
    if previous is not None and not 0<=write-previous<=76:errors.append("visible_CPU_work_over_76")
    if h%3 or not 0<=h<228 or resume!=write+((228-h)%228)//3:errors.append("actual_WSYNC_resume_boundary")
    if previous is not None and not 0<=resume-previous<=76:errors.append("visible_resume_gap_over_76")
    return errors
assert not body_error(100,150,176,150)
assert "visible_CPU_work_over_76" in body_error(100,226,252,150)
assert "actual_WSYNC_resume_boundary" in body_error(100,150,177,150)
assert "visible_resume_gap_over_76" in body_error(100,150,252,150)
e=Path(sys.argv[1]);n=int(sys.argv[2]);assert hashlib.sha256((e/'c1/loaded.bin').read_bytes()).hexdigest()=="fd09e1de7392fdd85a28d97d989ed5b9299b436a5704935ea3435d491b6b3b32"
frame=1;blank=True;previous=None;pending={};stats=collections.Counter();errors=[];perframe=collections.Counter()
with gzip.open(e/'c1/tia.log.gz','rt') as f:
 for line in f:
    s=line.strip().split(',');tag=s[0]
    if tag=="VERIFY_TIA_UPDATED":
        reg,val,cy,h=map(int,s[1:])
        if reg==1:blank=bool(val&2)
        if reg==2:pending[cy]=(h,not blank,frame,previous)
    elif tag=="H5_RESUME":
        write,resume=map(int,s[1:])
        if write in pending:
            h,visible,owner,prev=pending.pop(write)
            if visible and owner>3:
                perframe[owner]+=1;stats["visible_WSYNC_pairs"]+=1
                if prev is not None:
                    stats["max_visible_CPU_work_to_WSYNC"]=max(stats["max_visible_CPU_work_to_WSYNC"],write-prev)
                    stats["max_visible_resume_gap"]=max(stats["max_visible_resume_gap"],resume-prev)
                for err in body_error(prev,write,resume,h):
                    stats["errors"]+=1
                    if len(errors)<100:errors.append([owner,err,prev,write,resume,h])
        previous=resume
    elif tag=="CABIN_FRAME":
        actual=int(s[1]);assert actual==frame
        if actual==n:break
        frame+=1
assert frame==n
missing=[(cy,v) for cy,v in pending.items() if v[1] and 3<v[2]<=n]
stats["unpaired_visible_WSYNC"]=len(missing)
out={"frames":n,"mature_frames_with_visible_WSYNC":len(perframe),"counts":stats,"visible_WSYNC_count_range":[min(perframe.values()),max(perframe.values())],"error_samples":errors,"unpaired_samples":missing[:100],"negative_controls_passed":3,"scope":"Observed actual CPU cycles and actual halt completion in mature native visible intervals. First three startup intervals excluded from kernel-path acceptance; stable NTSC is audited separately. No universal WCET claim."}
(e/"native-raster-audit.json").write_text(json.dumps(out,indent=2));print(json.dumps(out));assert not errors and not missing
