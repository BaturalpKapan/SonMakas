from o_ortak import *
S = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal/sonra'
new = np.load('G_yeni.npy')   # region j 504..1512, i 1008..2016
for lab in ('Landscape3', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0'):
    c = CELLS[lab]; k = INFO[lab]['key']; got = W(k, S); old = W(k)
    exp = new[c[1]*504-504:c[1]*504-504+505, c[0]*504-1008:c[0]*504-1008+505]
    other = [L[x] for x in range(14) if x != GM and (got[x] != old[x]).any()]
    print('%-14s GM exact: %s (max diff %d)  other layers changed: %s  >127 tile %.3f' % (lab, bool((got[GM] == exp).all()), np.abs(got[GM]-exp).max(), other or 'none', (got[GM] > 127).mean()))
g = {k: W(k, S)[GM] for k in ('Landscape3', 'Ag_Zemin_2_m1', 'Ag_Zemin_2_0', 'Landscape4', 'Landscape', 'DagCevresi_03_01', 'DagCevresi_04_01', 'DagCevresi_05_02', 'DagCevresi_05_03', 'DagCevresi_04_04')}
pairs = [('L3|Ag2_-1', g['Landscape3'][:, -1], g['Ag_Zemin_2_m1'][:, 0]), ('Ag2_-1|Ag2_0', g['Ag_Zemin_2_m1'][-1], g['Ag_Zemin_2_0'][0]),
         ('L3|L4', g['Landscape3'][-1], g['Landscape4'][0]), ('L3|Landscape', g['Landscape3'][:, 0], g['Landscape'][:, -1]),
         ('L3|DagC_03_01', g['Landscape3'][0], g['DagCevresi_03_01'][-1]), ('Ag2_-1|DagC_04_01', g['Ag_Zemin_2_m1'][0], g['DagCevresi_04_01'][-1]),
         ('Ag2_-1|DagC_05_02', g['Ag_Zemin_2_m1'][:, -1], g['DagCevresi_05_02'][:, 0]), ('Ag2_0|L4', g['Ag_Zemin_2_0'][:, 0], g['Landscape4'][:, -1]),
         ('Ag2_0|DagC_05_03', g['Ag_Zemin_2_0'][:, -1], g['DagCevresi_05_03'][:, 0]), ('Ag2_0|DagC_04_04', g['Ag_Zemin_2_0'][-1], g['DagCevresi_04_04'][0])]
for n, a, b in pairs: print('seam %-18s max diff %d' % (n, np.abs(a - b).max()))
for k in ('Landscape4', 'Landscape', 'DagCevresi_03_01', 'DagCevresi_04_01', 'DagCevresi_05_02', 'DagCevresi_05_03', 'DagCevresi_04_04'):
    print('neighbour %-18s GM unchanged: %s' % (k, bool((W(k, S)[GM] == W(k)[GM]).all())))
