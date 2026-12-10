#!/usr/bin/env python3
"""Static dependency check for a mods folder (client or server side).

  python3 -I deps.py <mods-dir> client|server

Reads every jar's META-INF/neoforge.mods.toml (and nested jar-in-jar jars), then checks each dependency
the way NeoForge 1.21.1 does: `type` decides required/optional/incompatible, and a missing `type` means
REQUIRED (old `mandatory = false` is ignored -- that is what bit Jurassic Reborn -> JEI). Dependencies
whose `side` doesn't apply to the chosen side are skipped. Version ranges are checked on numeric parts only;
minecraft/neoforge ranges are not checked (many 1.21.1 mods declare [1.21,1.21.1) and load fine).

Exit 1 if anything required is missing/too old or an incompatible mod is present.
"""
import io, re, sys, tomllib, zipfile

BUILTIN = {'minecraft': '1.21.1', 'neoforge': '21.1.999', 'java': '21', 'fml': '4', 'javafml': '4'}


def nums(v):
    return [int(x) for x in re.findall(r'\d+', str(v))[:4]] or [0]


def cmp(a, b):
    """Numeric compare, segment by segment on '-' ('1.21-2.4.11' < '1.21.1-2.6.27', like Maven)."""
    sa = [[int(x) for x in re.findall(r'\d+', p)] for p in str(a).split('+')[0].split('-')]
    sb = [[int(x) for x in re.findall(r'\d+', p)] for p in str(b).split('+')[0].split('-')]
    for x, y in zip(sa, sb):
        n = max(len(x), len(y))
        x = x + [0] * (n - len(x)); y = y + [0] * (n - len(y))
        if x != y:
            return (x > y) - (x < y)
    return 0


def in_range(ver, rng):
    """Maven-style range, e.g. [15,) (,2.0] [1.21.1,1.22) or a bare version (= minimum)."""
    rng = (rng or '*').strip()
    if rng in ('*', ''):
        return True
    for part in re.findall(r'[\[\(][^\]\)]*[\]\)]', rng) or [f'[{rng},)']:
        lo_inc, hi_inc = part[0] == '[', part[-1] == ']'
        lo, _, hi = part[1:-1].partition(',') if ',' in part else (part[1:-1], None, part[1:-1])
        ok = True
        if lo.strip():
            c = cmp(ver, lo.strip()); ok &= c > 0 or (c == 0 and lo_inc)
        if hi and hi.strip():
            c = cmp(ver, hi.strip()); ok &= c < 0 or (c == 0 and hi_inc)
        if ok:
            return True
    return False


def scan(z, src, mods, deps):
    names = set(z.namelist())
    manifest_ver = None
    if 'META-INF/MANIFEST.MF' in names:
        m = re.search(r'Implementation-Version:\s*(\S+)', z.read('META-INF/MANIFEST.MF').decode('utf8', 'replace'))
        manifest_ver = m.group(1) if m else None
    for tf in ('META-INF/neoforge.mods.toml', 'META-INF/mods.toml'):
        if tf in names:
            try:
                t = tomllib.loads(z.read(tf).decode('utf8', 'replace'))
            except Exception as e:
                print(f'  ! {src}: unreadable {tf}: {e}')
                break
            for m in t.get('mods', []):
                v = str(m.get('version', '0'))
                if '$' in v:
                    v = manifest_ver or '0'
                # NeoForge picks the newest copy when several jars embed the same mod.
                old = mods.get(m['modId'])
                if old is None or cmp(v, old[0]) > 0:
                    mods[m['modId']] = (v, src)
            for owner, lst in (t.get('dependencies') or {}).items():
                for d in lst if isinstance(lst, list) else []:
                    deps.append((owner, src, d))
            break
    for n in names:
        if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
            scan(zipfile.ZipFile(io.BytesIO(z.read(n))), f'{src} > {n.rsplit("/", 1)[-1]}', mods, deps)


def main():
    d, side = sys.argv[1], sys.argv[2].upper()
    import os
    mods, deps = {}, []
    for f in sorted(os.listdir(d)):
        if f.endswith('.jar'):
            try:
                scan(zipfile.ZipFile(os.path.join(d, f)), f, mods, deps)
            except zipfile.BadZipFile:
                print(f'  ! {f}: not a zip')
    bad = 0
    for owner, src, dep in deps:
        mid = dep.get('modId')
        dside = str(dep.get('side', 'BOTH')).upper()
        if dside not in ('BOTH', side):
            continue
        typ = str(dep.get('type', 'required')).lower()
        have = BUILTIN.get(mid) or (mods.get(mid) or (None,))[0]
        rng = dep.get('versionRange', '*')
        if typ == 'required':
            if have is None:
                legacy = ' (says mandatory=false, which NeoForge ignores)' if dep.get('mandatory') is False else ''
                print(f'MISSING  {owner} needs {mid} {rng}{legacy}  [{src}]'); bad += 1
            elif mid not in BUILTIN and not in_range(have, rng):
                print(f'VERSION  {owner} needs {mid} {rng}, pack has {have}  [{src}]'); bad += 1
        elif typ == 'optional' and have is not None and mid not in BUILTIN and not in_range(have, rng):
            print(f'VERSION  {owner} (optional) needs {mid} {rng} when present, pack has {have}  [{src}]'); bad += 1
        elif typ == 'incompatible' and have is not None and in_range(have, rng):
            print(f'CONFLICT {owner} is incompatible with {mid} {rng} (present {have})  [{src}]'); bad += 1
    print(f'{side}: {len(mods)} mod ids, {len(deps)} dependency entries, {bad} problem(s)')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
