import sys, re, io
L = io.open(sys.argv[1], encoding='utf-8', errors='replace').read().splitlines()
start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
for i, l in enumerate(L[start:], start):
    if 'GPU Profile for Frame' in l or 'Frame Time' in l: print(i, l.split('Display:')[1])
    if '┃' in l and 'ms' in l:
        parts = l.split('┃')
        name = parts[-2].rstrip(); inc = parts[2] if len(parts) > 3 else ''
        m = re.findall(r'([\d.]+) ms', inc)
        if m and float(m[-1]) >= float(sys.argv[3] if len(sys.argv) > 3 else 0.1): print('   %8s ms  %s' % (m[-1], name[:110]))
