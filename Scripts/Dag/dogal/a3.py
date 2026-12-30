exec(open('a2_bak.py').read().split("# rail centerline")[0])
c = w[GM]; a0 = e0[GM]; a1 = e1[GM]
for nm, h in [('el1', a1), ('max', np.maximum(a0, a1)), ('clip', np.clip(a0 + a1, 0, 255))]:
    print(nm, 'eq', (h == c).mean(), 'mean abs', np.abs(h - c).mean())
ok = (a0 == 0)
print('where el0=0: cur==el1', (c[ok] == a1[ok]).mean(), 'mean cur-el1', (c[ok] - a1[ok]).mean())
r = c[ok & (a1 > 50)] / a1[ok & (a1 > 50)]; print('ratio pct', np.percentile(r, [1, 10, 50, 90, 99]))
import collections; print(collections.Counter(np.round(c[ok & (a1 == 255)]).astype(int)).most_common(8))
