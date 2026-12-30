import sys, re, io
L = io.open(sys.argv[1], encoding='utf-8', errors='replace').read().splitlines()[int(sys.argv[2]):]
cur = None; out = []
for l in L:
    if 'GPU Profile for Frame' in l: cur = {}; out.append(cur)
    if cur is None or '┃' not in l or 'ms' not in l: continue
    p = l.split('┃'); name = p[-2].strip(); m = re.findall(r'([\d.]+) ms', p[2] if len(p) > 3 else '')
    if not m: continue
    v = float(m[-1])
    for key in ('CIM5_OLCUM (', 'BasePass', 'RenderVelocities(Opaque)', 'PrePass', 'DepthPass', 'ShadowDepths', 'Nanite::VisBuffer'):
        if name.startswith(key) and key + '#' not in cur:
            cur[key + '#'] = 1; cur[key] = v
    if name == 'Frame' or name.startswith('Frame '): cur.setdefault('frame', v)
for o in out:
    if 'CIM5_OLCUM (' in o: print({k: v for k, v in o.items() if not k.endswith('#')})
