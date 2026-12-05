#!/usr/bin/env bash
# ATARI2600 TOOLCHAIN v1, official binary lane 2026-12-05, Linux amd64.
# Usage: bash atari-toolchain-bootstrap.sh ACTIONS_ZIP NEW_DESTINATION
# No network, root, package-manager or game source changes. Destination must be new.
set -euo pipefail
export LC_ALL=C
[[ $# == 2 ]] || { echo "Usage: $0 ACTIONS_ZIP NEW_DESTINATION" >&2; exit 64; }
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]] || { echo 'Requires Linux x86_64' >&2; exit 65; }
archive=$(realpath "$1"); dest=$(realpath -m "$2")
[[ ! -e "$dest" ]] || { echo 'Destination must not exist; preserve old evidence' >&2; exit 65; }
for t in python3 file ldd readelf sha256sum xvfb-run Xvfb xauth ffmpeg ffprobe timeout; do command -v "$t" >/dev/null || { echo "Missing host dependency: $t" >&2; exit 69; }; done
# Exact Actions artifact 15923141516, run 47496574273, independently rehashed.
printf '%s  %s\n' b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b "$archive" | sha256sum -c -
mkdir -p "$dest"
python3 - "$archive" "$dest" <<'PY'
import hashlib,io,pathlib,sys,tarfile,zipfile
source,dest=sys.argv[1:]; dest=pathlib.Path(dest)
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None, 'ZIP CRC failed'
    ns=z.namelist(); assert len(ns)==len(set(ns)), 'duplicate ZIP members'
    payload=[n for n in ns if n.endswith('.tar.gz') and not n.endswith('/')]
    assert len(payload)==1, 'Expected exactly one toolchain tar.gz'
    p=payload[0]; b=z.read(p)
    expected=z.read(p+'.sha256').decode().split()[0]
    assert hashlib.sha256(b).hexdigest()==expected, 'Inner tar SHA mismatch'
with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:
    paths=set()
    for m in t.getmembers():
        q=pathlib.PurePosixPath(m.name)
        assert q.parts and q.parts[0]=='kit' and not q.is_absolute() and '..' not in q.parts and (m.isfile() or m.isdir()), m.name
        assert q not in paths, 'Duplicate tar entry'; paths.add(q)
    t.extractall(dest,filter='data')
root=dest/'kit'; manifest=root/'SHA256SUMS.txt'; assert manifest.is_file()
expected={}
for line in manifest.read_text().splitlines():
    h,n=line.split('  ',1); q=pathlib.PurePosixPath(n)
    assert not q.is_absolute() and '..' not in q.parts and q not in expected, n
    expected[q]=h
    assert hashlib.sha256((root/q).read_bytes()).hexdigest()==h,n
actual={pathlib.PurePosixPath(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and p!=manifest}
assert actual==set(expected), 'Manifest coverage mismatch'
assert len(expected)==50, 'Unexpected artifact contents'
print(f'ZIP CRC, tar SHA, and all {len(expected)} inner entries verified')
for n in ('bin/dasm','bin/stella','bin/gopher2600','bin/xdotool','smoke.asm','VERSIONS.txt','lib/libxdo.so.3'):
    assert (root/n).is_file(),f'Missing required payload: {n}'
PY
root="$dest/kit"; out="$dest/local-evidence"; mkdir -p "$out/home"
export PATH="$root/bin:$PATH" LD_LIBRARY_PATH="$root/lib"
export HOME="$out/home" XDG_CONFIG_HOME="$out/home/config" XDG_DATA_HOME="$out/home/data" XDG_CACHE_HOME="$out/home/cache"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
cd "$out"
{ uname -a; cat /etc/os-release; ldd --version | head -1; ffmpeg -version | head -1; } > host.txt
cat > binaries.lock <<'EOF'
cfb23732297a4fe1c8d4a78d44206037d97733aedb2772503bbf029a4aa91291  dasm
e1f89b28a26528214f4288498811e1356459ad55498e1e0e00925e876515cee0  stella
9ed97d256504cf0c0052444f8f37e49ffd357ff90532b03d90d98c56a4547da5  gopher2600
a21dba4297e197ef27035071f6a36061cc8604ac360df19792db99ad3fd9a5f5  xdotool
EOF
(cd "$root/bin"; sha256sum -c "$out/binaries.lock")
for t in dasm stella gopher2600 xdotool; do
 chmod u+x "$root/bin/$t"
 file "$root/bin/$t" | tee "$t.file"
 readelf -h -d -V "$root/bin/$t" > "$t.elf"
 grep -q 'Advanced Micro Devices X86-64' "$t.elf"
 ldd "$root/bin/$t" > "$t.ldd" 2>&1
 ! grep -Eq 'not found|version .* not found' "$t.ldd"
done
(dasm 2>&1 || true) > dasm.version
grep -q '^DASM 2.20.14.1$' dasm.version
xvfb-run -a timeout 15 stella -help > stella.version 2>&1 || true
grep -q 'Stella version 6.7.1' stella.version
if command -v go >/dev/null; then go version -m "$root/bin/gopher2600" > gopher-build-info.txt; grep -q 'vcs.revision=1b07252776ad92011bfcc3cb7a3fae524f5e1133' gopher-build-info.txt; fi
# Independently check both identical outputs against the known fixture digest.
dasm "$root/smoke.asm" -f3 -ofirst.bin -lfirst.lst -sfirst.sym | tee dasm1.log
dasm "$root/smoke.asm" -f3 -osecond.bin | tee dasm2.log
cmp first.bin second.bin
[[ $(wc -c < first.bin) == 4096 ]]
printf '%s  %s\n' 089971559b94a4f80623be854012ab373a7fc102afb4c3933c14cd2b481e9f73 first.bin | sha256sum -c -
sha256sum first.bin > smoke-rom.sha256
echo DASM_SMOKE_PASS
# Actual emulation: fresh baseline then independent 1800-frame replay.
timeout 90 gopher2600 regress add -frames 1800 "$out/first.bin" | tee gopher-add.log
timeout 90 gopher2600 regress run | tee gopher-run.log
grep -aEq 'regression tests: 1 success, 0 fail' gopher-run.log
echo GOPHER_SMOKE_PASS
# No dependence on ImageMagick X11 support. Real native emulator input and RGB snapshots.
ffmpeg -hide_banner -devices 2>&1 | grep x11grab > ffmpeg-x11grab.txt
export out
timeout 45 xvfb-run -a -s '-screen 0 1024x768x24' bash -s <<'CAPTURE'
set -euo pipefail
stella -fullscreen 0 -vsync 0 -video software -autopause 0 -bs 4K -format NTSC -audio.enabled 0 "$out/first.bin" > stella.log 2>&1 &
p=$!; trap 'kill "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true' EXIT
w=''
for i in $(seq 1 100); do kill -0 "$p"; w=$(xdotool search --onlyvisible --pid "$p" 2>/dev/null | tail -1 || true); test -z "$w" || break; sleep .15; done
test -n "$w"; xdotool windowfocus "$w"
capture(){ ffmpeg -hide_banner -loglevel error -f x11grab -window_id "$w" -draw_mouse 0 -framerate 5 -i "$DISPLAY" -frames:v 1 -threads 1 -y "$1"; }
sleep 2; capture before.png
xdotool keydown space; sleep 1; capture pressed.png
xdotool keyup space; sleep 1; capture released.png
kill -0 "$p"
CAPTURE
python3 - <<'PY' | tee pixel-oracle.log
from collections import Counter
from subprocess import check_output
sets=[]
for p in ('before.png','pressed.png','released.png'):
    raw=check_output(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'])
    c=Counter(zip(raw[::3],raw[1::3],raw[2::3])); n=sum(c.values()); assert n>0
    large={k:v for k,v in c.items() if v>n*.10}; print(p,n,large); sets.append(set(large))
a,b,c=sets
assert {(194,61,60),(55,61,193)}<=a and {(61,151,60),(55,61,193)}<=b
assert a==c and a-b and b-a
print('STELLA_NATIVE_FIRE_SMOKE_PASS')
PY
sha256sum before.png pressed.png released.png > screenshots.sha256
# Preserve logs and evidence, not emulator caches; no mutation of the original kit.
(cd "$out"; find . -path './home' -prune -o -type f ! -name SHA256SUMS.txt -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS.txt)
echo "LOCAL_TOOLCHAIN_SMOKE_PASS: $root"
echo "Use: export PATH='$root/bin':\"\$PATH\" LD_LIBRARY_PATH='$root/lib'"
