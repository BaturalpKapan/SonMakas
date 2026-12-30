exec(open('g1_uret.py').read().split('# ---------------- report')[0].replace('range(2500)', 'range(2500)'))
dcl = ndi.distance_transform_edt(~cl)
bad = E & (dtr < 4) & ~fix & (new > 0)
print('bad px', bad.sum(), 'M mean on bad', M[bad].mean(), 'cur mean on bad', cur[bad].mean(), 'F mean', F[bad].mean(), 'C mean', C[bad].mean())
print('cur>0 within 3.3m of cl in E:', int((E & (dcl <= 3.3) & (cur > 0)).sum()), 'of', int((E & (dcl <= 3.3)).sum()))
for lab in EDIT:
    s_ = sl(CELLS[lab]); print(lab, 'cur>0 within 3.3m cl', int(((dcl[s_] <= 3.3) & (cur[s_] > 0)).sum()), 'GravelOnSoil<255 there', int(((dcl[s_] <= 3.3) & (WL[L.index("GravelOnSoil")][s_] < 255)).sum()), 'n', int((dcl[s_] <= 3.3).sum()))
bt = E & (dtu < 4) & ~fix & (new > 0); print('tunnel bad', bt.sum(), 'M', M[bt].mean(), 'cur', cur[bt].mean())
