# SonMakas — P4 dag tuneli: tunel agzi (portal), tunel tupu 6 m modulu, tas istinat duvari 6 m.
# Kullanim: python tunel_uret.py <cikis_klasoru>
# Stil rehberi: dokusuz duz renkli PBR, detay geometriyle (tek tek kesme taslar), metre, tek mesh.
# Eksenler (modelde): +X tunelin icine dogru (ray yonu), Y yanal, Z yukari. Ray ust kotu Z=0.
# Trenler sahnede 1.5 olcekte: ~4.4 m genis, ~5.8 m yuksek -> ic acilik 7.6 m, kilit tasi alti 7.8 m.
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cevre_lib as L
from cevre_lib import Builder, box, hull, write_glb

L.MATS.update({
    'Kumtasi':      dict(color=[0.565, 0.462, 0.328]),
    'KumtasiAcik':  dict(color=[0.610, 0.505, 0.365]),
    'KumtasiGri':   dict(color=[0.470, 0.420, 0.350]),
    'Trim':         dict(color=[0.871, 0.694, 0.418]),
    'Mortar':       dict(color=[0.171, 0.147, 0.122]),
    'TunelIc':      dict(color=[0.120, 0.108, 0.092]),   # isinsiz ic yuzey, koyu tas
    'TunelIcAcik':  dict(color=[0.200, 0.180, 0.150]),
    'KoyuDemir':    dict(color=[0.053, 0.067, 0.056], metal=0.3, rough=0.6),
    'Balast':       dict(color=[0.150, 0.135, 0.118]),
})
TAS = ['Kumtasi', 'KumtasiAcik', 'KumtasiGri']

RI = 3.8      # ic yaricap (kemer) ve yarim acilik
ZS = 4.0      # kemer ayagi (uzengi) kotu
TH = 0.6      # tup cidar kalinligi

def opening(n=24, r=RI, zs=ZS):
    """Acikligin ic konturu (y,z): sol taban -> sol ayak -> kemer -> sag ayak -> sag taban."""
    pts = [(-r, 0.0), (-r, zs)]
    for k in range(1, n):
        a = math.pi - math.pi * k / n
        pts.append((r * math.cos(a), zs + r * math.sin(a)))
    pts += [(r, zs), (r, 0.0)]
    return np.array(pts)

def extrude_strip(b, mat, inner, outer, x0, x1, caps=True, flip=False):
    """Ayni nokta sayili ic/dis konturlar arasi U-kesitli kabugu X boyunca uzatir (ic, dis, uc yuzleri)."""
    n = len(inner)
    def quad_strip(C, sign):
        V = []; F = []; N = []
        for i in range(n - 1):
            p, q = C[i], C[i + 1]
            quad = [[x0, *p], [x1, *p], [x1, *q], [x0, *q]]
            o = len(V); V += quad
            e = np.array(q) - np.array(p); nn = np.array([0, -e[1], e[0]]) * sign
            nn = nn / (np.linalg.norm(nn) + 1e-9); N += [nn] * 4
            F += [[o, o + 1, o + 2], [o, o + 2, o + 3]] if sign > 0 else [[o, o + 2, o + 1], [o, o + 3, o + 2]]
        b.add(mat, V, F, N)
    quad_strip(inner, -1 if not flip else 1)   # ic yuzey: normaller iceri (aciklik merkezine)
    quad_strip(outer, 1 if not flip else -1)
    if caps:
        for x, s in ((x0, -1), (x1, 1)):
            V = []; F = []
            for i in range(n - 1):
                o = len(V)
                V += [[x, *inner[i]], [x, *outer[i]], [x, *outer[i + 1]], [x, *inner[i + 1]]]
                F += [[o, o + 1, o + 2], [o, o + 2, o + 3]] if s > 0 else [[o, o + 2, o + 1], [o, o + 3, o + 2]]
            b.add(mat, V, F, [[s, 0, 0]] * len(V))

def offset_contour(C, d):
    """Konturu disari d kadar kaydir (U sekli icin: yanlar Y'de, kemer radyal)."""
    out = []
    for y, z in C:
        if z <= ZS + 1e-6:
            out.append((y + math.copysign(d, y), z))
        else:
            r = math.hypot(y, z - ZS); out.append((y * (r + d) / r, ZS + (z - ZS) * (r + d) / r))
    return np.array(out)

def wedge(b, mat, a0, a1, r0, r1, x0, x1, zc=ZS):
    P = []
    for a in (a0, a1):
        for r in (r0, r1):
            for x in (x0, x1):
                P.append([x, r * math.cos(a), zc + r * math.sin(a)])
    hull(b, mat, np.array(P), smooth=20)

# --------------------------------------------------------------------------------------------
def tunel_tupu(rng, Lm=6.0):
    """6 m duz tup modulu. Pivot: giris ucu, ray ekseni, Z=0. +X boyunca uzanir."""
    b = Builder()
    inner = opening(); outer = offset_contour(inner, TH)
    extrude_strip(b, 'TunelIc', inner, outer, 0.0, Lm, caps=False)
    # dis kabugun ust kenarinda kalinlik: uclarda halka kaburgalar (ek yerini de orter)
    for xc in (0.0, Lm):
        x0, x1 = xc - 0.22, xc + 0.22
        ri = offset_contour(inner, -0.06); ro = offset_contour(inner, TH + 0.12)
        extrude_strip(b, 'TunelIcAcik', ri, ro, x0, x1, caps=True)
    # taban: balast yatagi (ust yuzu Z=-0.01; ray traversleri ustune oturur). Tunelin ustu
    # landscape ile kapandigi icin rayin altinda zemin yok; tabani tup kendisi tasir.
    box(b, 'Balast', (Lm / 2, 0, -0.21), (Lm + 0.1, 2 * RI + 0.02, 0.4), 0.0)
    # yan banketler (bakim yolu kenari) ve drenaj kanali kapagi
    for s in (-1, 1):
        box(b, 'TunelIcAcik', (Lm / 2, s * (RI - 0.35), 0.12), (Lm, 0.7, 0.24), 0.02)
    # duvarda kablo konsolu + kablo
    for s in (-1, 1):
        for x in np.arange(0.75, Lm, 1.5):
            box(b, 'KoyuDemir', (x, s * (RI - 0.08), 2.3), (0.05, 0.16, 0.05), 0.005)
        L.cyl(b, 'KoyuDemir', (0, s * (RI - 0.14), 2.33), (Lm, s * (RI - 0.14), 2.33), 0.035, seg=6)
    return b

# --------------------------------------------------------------------------------------------
def tas_duvar_yuzu(b, rng, y0, y1, z0, z1, xface, skip, hc=0.55, Lmin=0.8, Lmax=1.45, prot=(0.03, 0.07)):
    """Duz bir duvar yuzune sirali kesme tas dizileri. skip(y,z,hw,hh) True ise tas konmaz."""
    z = z0; row = 0
    while z < z1 - 0.05:
        h = min(hc, z1 - z); y = y0 - (rng.uniform(0.2, 0.7) if row % 2 else 0.0)
        while y < y1 - 0.05:
            ln = rng.uniform(Lmin, Lmax); ya, yb = max(y, y0), min(y + ln, y1)
            if yb - ya > 0.25:
                cy, cz = (ya + yb) / 2, z + h / 2
                pieces = [(ya, yb)] if not skip(cy, cz, (yb - ya) / 2, h / 2) else []
                if not pieces:   # kemer/kenar yaninda kucuk taslara bol
                    k = max(2, int((yb - ya) / 0.3)); e = np.linspace(ya, yb, k + 1)
                    pieces = [(e[i], e[i + 1]) for i in range(k) if not skip((e[i] + e[i + 1]) / 2, cz, (e[i + 1] - e[i]) / 2, h / 2)]
                for pa, pb in pieces:
                    p = rng.uniform(*prot)
                    box(b, TAS[rng.integers(3)], (xface - p / 2, (pa + pb) / 2, cz), (p + 0.02, pb - pa - 0.04, h - 0.04), 0.025)
            y += ln
        z += h; row += 1

def tunel_agzi(rng, W=16.0, H=11.5, kanat=8.0, kanat_aci=28.0):
    """Tunel agzi. Pivot: on yuz ortasi, ray ekseni, Z=0. Tup +X yonune (dagin icine) devam eder.
    On yuz X=0'da, duvar govdesi X=0..1.0 arasinda. Kanat duvarlari -X yonune (disari) acilir."""
    b = Builder()
    RV = RI + 0.85                     # kemer taslarinin dis yaricapi
    D = 1.0
    # --- govde (harc rengi dolgu; taslar bunun onune biner) ---
    for s in (-1, 1):                  # ayaklar
        y_in, y_out = s * (RI + 0.6), s * W / 2
        box(b, 'Mortar', (D / 2, (y_in + y_out) / 2, H / 2), (D, abs(y_out - y_in), H), 0.01)
    n = 24
    for k in range(n):                 # kemer ustu dolgu seritleri (konveks prizmalar)
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        ya, yb = RV * math.cos(a0), RV * math.cos(a1)
        za, zb = ZS + RV * math.sin(a0), ZS + RV * math.sin(a1)
        P = [[x, y, z] for x in (0.0, D) for (y, z) in ((ya, za - 0.3), (yb, zb - 0.3), (ya, H), (yb, H))]
        hull(b, 'Mortar', np.array(P), smooth=5)
    # --- on yuz kesme taslari ---
    def skip(cy, cz, hw, hh):
        if abs(cy) + hw > W / 2 - 0.55: return True                      # koseler pilastr
        if cz - hh < 0.6: return True                                     # kaide bandi
        if cz + hh > H - 0.9: return True                                 # korniz
        if cz - hh < ZS + 0.2 and abs(cy) - hw < RI + (0.9 if int((cz-0.6)/0.55) % 2 == 0 else 0.6) - 0.02: return True  # ayak taslari bolgesi
        for yy in (cy - hw, cy + hw):
            for zz in (cz - hh, cz + hh):
                if zz > ZS - 0.1 and math.hypot(yy, max(zz - ZS, 0)) < RV + 0.03: return True
        return False
    tas_duvar_yuzu(b, rng, -W / 2, W / 2, 0.6, H - 0.9, 0.0, skip)
    # --- kemer taslari (voussoir) + kilit tasi ---
    nv = 15
    for k in range(nv):
        a0, a1 = math.pi * k / nv + 0.006, math.pi * (k + 1) / nv - 0.006
        key = (k == nv // 2)
        wedge(b, 'Trim' if key else ('KumtasiAcik' if k % 2 else 'Kumtasi'), a0, a1, RI, RV + (0.45 if key else 0.0),
              -0.12 - (0.12 if key else 0.0), D * 0.6)
    # --- ayak taslari (uzun-kisa koseleme) ---
    for s in (-1, 1):
        z = 0.6; i = 0
        while z < ZS - 0.01:
            h = min(0.55, ZS - z); w = 0.9 if i % 2 == 0 else 0.6
            yc = s * (RI + w / 2)
            box(b, 'KumtasiAcik' if i % 2 else 'Kumtasi', (-0.06, yc, z + h / 2), (0.32, w - 0.03, h - 0.03), 0.03)
            z += h; i += 1
        box(b, 'Trim', (-0.08, s * (RI + 0.55), ZS + 0.12), (0.4, 1.3, 0.24), 0.03)   # uzengi bandi
    # --- kaide, pilastrlar, korniz, parapet ---
    for s in (-1, 1):
        box(b, 'Stone', (-0.05, s * (RI + 0.6 + (W / 2 - RI - 0.6) / 2), 0.3), (0.3, W / 2 - RI - 0.6, 0.6), 0.03)
        box(b, 'Kumtasi', (-0.1, s * (W / 2 - 0.3), (H - 0.9) / 2 + 0.3), (0.4, 0.6, H - 0.9 - 0.6), 0.03)
        for z in np.arange(0.6, H - 0.9, 0.55 * 2):
            box(b, 'KumtasiAcik', (-0.14, s * (W / 2 - 0.3), z + 0.27), (0.44, 0.66, 0.5), 0.03)
    box(b, 'Trim', (-0.18, 0, H - 0.75), (0.56, W + 0.3, 0.3), 0.04)     # korniz alt
    box(b, 'Trim', (-0.25, 0, H - 0.5), (0.7, W + 0.5, 0.2), 0.04)       # korniz ust
    box(b, 'Stone', (0.35, 0, H - 0.05), (0.9, W + 0.1, 0.7), 0.04)      # parapet / kapak
    # --- kitabe (yazi yok; malzeme ile) ---
    zk = ZS + RV + 0.95
    box(b, 'Trim', (-0.1, 0, zk), (0.24, 3.4, 1.0), 0.03)
    box(b, 'Sign', (-0.15, 0, zk), (0.24, 3.0, 0.7), 0.02)
    # --- kanat (istinat) duvarlari ---
    for s in (-1, 1):
        ang = math.radians(kanat_aci) * s
        root = np.array([0.4, s * (W / 2 - 0.2)])
        dirv = np.array([-math.cos(ang), math.sin(ang) * 1.0])   # disari ve yana acilir
        dirv = np.array([-math.cos(math.radians(kanat_aci)), s * math.sin(math.radians(kanat_aci))])
        nseg = 8
        for i in range(nseg):
            t0, t1 = i / nseg, (i + 1) / nseg
            h0 = H - 0.6 - (H - 2.6) * t0; h1 = H - 0.6 - (H - 2.6) * t1
            p0 = root + dirv * kanat * t0; p1 = root + dirv * kanat * t1
            nrm = np.array([dirv[1], -dirv[0]]) * (-s)            # duvarin on yuzu (ray tarafi)
            th0, th1 = 0.9, 0.6
            P = []
            for p, h in ((p0, h0), (p1, h1)):
                for off, z in ((0.0, 0.0), (0.0, h), (-th0, 0.0), (-th1, h)):
                    q = p + nrm * off
                    P.append([q[0], q[1], z])
            hull(b, 'Mortar', np.array(P), smooth=5)
            # on yuze taslar
            for z in np.arange(0.0, min(h0, h1) - 0.3, 0.55):
                c = (p0 + p1) / 2 + nrm * 0.03
                ln = np.linalg.norm(p1 - p0)
                Rm = np.array([[dirv[0], -nrm[0], 0], [dirv[1], -nrm[1], 0], [0, 0, 1]])
                Rm = np.stack([np.append(dirv, 0), np.append(nrm, 0), [0, 0, 1]], 1)
                off = (0.25 if (int(z / 0.55) % 2) else -0.2)
                box(b, TAS[rng.integers(3)], (c[0] + dirv[0] * off * 0.3, c[1] + dirv[1] * off * 0.3, z + 0.27),
                    (ln - 0.05, 0.08, 0.5), 0.02, Rm)
        endp = root + dirv * kanat
        L.beam(b, 'Trim', (root[0], root[1], H - 0.6 + 0.1), (endp[0], endp[1], 2.0 + 0.1), 0.95, 0.22)
        L.beam(b, 'Trim', (root[0] - nrm[0] * 0.0, root[1], 0.15), (endp[0], endp[1], 0.15), 0.3, 0.3)
    # taban: agiz onunde 2.5 m (landscape deliginin altini kapatir) + tup baslangici
    # Genis onluk: agiz onunde 12 m, yanlara +-9 m. Ust yuzu Z=-0.01: landscape'in (Z>=0) altinda kalir,
    # sadece landscape deliginin oldugu yerde gorunur. Iceride tup tabaniyla birlesir.
    box(b, 'Balast', ((-12.0 + 1.2) / 2, 0, -0.21), (13.2, 18.0, 0.4), 0.0)
    # tup baslangici (ilk 1 m, govdeye gomulu)
    inner = opening(); outer = offset_contour(inner, TH)
    extrude_strip(b, 'TunelIc', inner, outer, 0.0, 1.2, caps=False)
    return b

# --------------------------------------------------------------------------------------------
def istinat_duvari(rng, Lm=6.0, H=4.0):
    """Tas istinat duvari 6 m. Pivot: taban on kenar ortasi. On yuz -Y'ye bakar, hafif sevli (10:1).
    Yan yana +X'te 6 m kaydirarak dizilir."""
    b = Builder()
    batter = H / 10.0
    P = [[x, y, z] for x in (-Lm / 2, Lm / 2) for (y, z) in ((0, 0), (batter, H), (1.2, 0), (1.0, H))]
    hull(b, 'Mortar', np.array(P), smooth=5)
    z = 0.0; row = 0
    while z < H - 0.3:
        h = 0.5; x = -Lm / 2 - (rng.uniform(0.2, 0.6) if row % 2 else 0)
        yfa = batter * (z + h / 2) / H
        while x < Lm / 2 - 0.05:
            ln = rng.uniform(0.7, 1.3); xa, xb = max(x, -Lm / 2), min(x + ln, Lm / 2)
            if xb - xa > 0.2:
                p = rng.uniform(0.03, 0.07)
                Rm = L.R('x', -math.degrees(math.atan(batter / H)))
                box(b, TAS[rng.integers(3)], ((xa + xb) / 2, yfa - p / 2, z + h / 2), (xb - xa - 0.04, p + 0.02, h - 0.04), 0.025, Rm)
            x += ln
        z += h; row += 1
    box(b, 'Trim', (0, batter + 0.35, H + 0.1), (Lm + 0.01, 1.0, 0.2), 0.03)   # kapak tasi
    for xx in (-Lm / 2 + 1.5, Lm / 2 - 1.5):                                     # barbakan (su delikleri)
        box(b, 'KoyuDemir', (xx, 0.02, 0.8), (0.14, 0.08, 0.14), 0.01)
    return b

# --------------------------------------------------------------------------------------------
MODELLER = [
    ('SM_Tunel_Agzi', tunel_agzi, 11),
    ('SM_Tunel_Tup_6m', tunel_tupu, 12),
    ('SM_IstinatDuvari_Tas_6m', istinat_duvari, 13),
]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'cikis'
    os.makedirs(out, exist_ok=True)
    man = []
    for name, fn, seed in MODELLER:
        b = fn(np.random.default_rng(seed))
        write_glb(os.path.join(out, name + '.glb'), name, b)
        lo, hi = b.bounds()
        man.append(dict(name=name, tris=int(b.tris()), bounds_min=np.round(lo, 2).tolist(), bounds_max=np.round(hi, 2).tolist(),
                        materials=sorted(b.parts.keys())))
        print(name, b.tris(), np.round(lo, 2), np.round(hi, 2))
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
