exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
# READ-ONLY test: build RT from PNG and compare readback to the intended values
for k in ['L3_DAG_yeni', 'AgZemin_dag_yeni']:
    rt = rt_from_png(OUT + '/%s_rg.png' % k)
    got, px = rt_read(rt)
    want = png_vals(OUT + '/%s.be16' % k)
    diff = [i for i in range(len(want)) if got[i] != want[i]]
    print(k, 'mismatch', len(diff), 'first', [(i, got[i], want[i], px[i]) for i in diff[:3]])
    nonint = sum(1 for c in px if abs(c.r*255-round(c.r*255)) > 0.01 or abs(c.g*255-round(c.g*255)) > 0.01)
    print('  nonint', nonint)
print('DONE')
