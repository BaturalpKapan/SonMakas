import json, sys
D = json.load(open('delik_derinlik.json')); S = json.load(open('yapi_derinlik.json'))
res = {}
for lab in D:
    v = D[lab]; N = v['N']; px = v['OW'] / N; CZ = v['CAMZ']
    ld = v['depth']; sd = S[lab]['depth']
    def loc(r, c):  # pixel center -> local (x, y) cm
        return (N/2 - (r + .5)) * px - 700, ((c + .5) - N/2) * px
    hole = [[ld[r*N+c] > 100000 for c in range(N)] for r in range(N)]
    unc = []; cov = 0; tot = 0
    for r in range(N):
        for c in range(N):
            if not hole[r][c]: continue
            tot += 1
            if sd[r*N+c] < 100000: cov += 1; continue
            # neighbour landscape height
            hs = []
            for k in range(1, 30):
                for rr, cc in ((r-k, c), (r+k, c), (r, c-k), (r, c+k)):
                    if 0 <= rr < N and 0 <= cc < N and not hole[rr][cc]: hs.append(CZ - ld[rr*N+cc])
                if hs: break
            x, y = loc(r, c)
            unc.append((x, y, min(hs) if hs else None, max(hs) if hs else None))
    print('=====', lab, 'hole px', tot, 'covered', cov, 'uncovered', len(unc), '(px=%.1fcm)' % px)
    res[lab] = unc
    # ascii map 50 cm
    step = 4
    print('rows: local x (m, neg = outside, step 0.5); cols: y -15..15 m step 0.5   .=LS  o=hole covered  X=hole UNCOVERED  #=hole uncovered on slope(>1m)')
    for r in range(0, N, step):
        x, _ = loc(r, 0)
        if x < -2500 or x > 1100: continue
        row = ''
        for c in range(0, N, step):
            _, y = loc(0, c)
            if abs(y) > 1500: continue
            cells = [(rr, cc) for rr in range(r, r+step) for cc in range(c, c+step)]
            h = [q for q in cells if hole[q[0]][q[1]]]
            if not h: row += '.'; continue
            u = [q for q in h if sd[q[0]*N+q[1]] > 100000]
            row += 'o' if not u else 'X'
        print('%6.1f %s' % (x/100, row))
json.dump(res, open('delik_acik.json', 'w'))
