"""SonMakas - Raylarin altini GravelOnSoil (balast) katmaniyla duzgun boyar.

Calistirma (Output Log > Cmd):
  py "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/balast_v2.py"

Ne yapar:
- rail_centers.json: her ray parcasinin travers merkezleri (mesh geometrisinden olculdu).
- Parcalari uc uca birlestirip uzun, kesintisiz hatlar yapar; hafif yumusatir,
  her 3 m'de bir nokta alip EGRI (curve) spline'a cevirir.
- Her yerde AYNI genislik: kenarlar raya paralel kalir, makaslarda iceri-disari yapmaz.
- Sadece boya katmanina dokunur; yukseklik, raylar, spline'lar degismez.
- Haritayi KAYDETMEZ. Tek Ctrl+Z ile geri alinir ('Ray alti balast v2').
- Baslamadan once diskteki .umap'i Saved/BalastV2_Yedek'e kopyalar.
Ayarlar asagida (YARIM_GENISLIK, YUMUSAMA).
"""
import unreal as u, json, pathlib, shutil, datetime, math

# ---- Ayarlar (cm) ----
KATMAN = 'GravelOnSoil'
KATMAN_ASSET = '/Game/Maps/TrainStatiton_Halka_sharedassets/GravelOnSoil_LayerInfo'
YARIM_GENISLIK = 200.0   # ray merkezinden tam balasta kadar (traversler 187.5 cm)
YUMUSAMA = 120.0         # kenarda balastin topraga karisma bandi
ARALIK = 300.0           # spline nokta araligi
PARCA = 20000.0          # bir apply cagrisindaki en uzun hat (200 m)
ALT_BOLUM = 6
MOD = 'paint'            # 'probe' = sadece bilgi yazdir, 'paint' = boya

W = pathlib.Path(__file__).parent
MAP = '/Game/Maps/TrainStatiton_Halka'
cfg = W / 'mod.txt'
if cfg.exists():
    MOD = cfg.read_text().strip() or MOD

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith(MAP + '.'), 'Once TrainStatiton_Halka haritasini ac.'

def log(*a):
    print('BALAST2', *a)

# ---------- 1) Ray merkez hatlarini kur ----------
plan = json.loads((W / 'rail_centers.json').read_text())
paths = []
for p in plan['paths']:
    pts = [tuple(x[:2]) for x in p['points']]
    if len(pts) >= 2:
        paths.append({'name': p['name'], 'pts': pts})

def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def unit(a, b):
    d = dist(a, b) or 1.0
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)

# Uc uca gelen parcalari birlestir (ayni yonde devam edenler)
def try_join(chain, others):
    for k, o in enumerate(others):
        for rev in (False, True):
            q = o['pts'][::-1] if rev else o['pts']
            if dist(chain[-1], q[0]) < 150:
                d1 = unit(chain[-2], chain[-1]); d2 = unit(q[0], q[1])
                if d1[0] * d2[0] + d1[1] * d2[1] > 0.97:
                    return k, q
    return None, None

pool = paths[:]
chains = []
while pool:
    c = pool.pop(0)
    pts = list(c['pts']); names = [c['name']]
    for _ in range(2):
        while True:
            k, q = try_join(pts, pool)
            if k is None: break
            names.append(pool[k]['name']); pool.pop(k)
            # ortusen uzatma noktalarini at
            while q and dist(pts[-1], q[0]) < 60: q = q[1:]
            pts += q
        pts.reverse()
    chains.append({'names': names, 'pts': pts})

def smooth(pts, r=2):
    if len(pts) < 2 * r + 2: return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a = max(0, i - r); b = min(len(pts), i + r + 1)
        out.append((sum(p[0] for p in pts[a:b]) / (b - a), sum(p[1] for p in pts[a:b]) / (b - a)))
    out.append(pts[-1]); return out

def resample(pts, step):
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + dist(a, b))
    L = cum[-1]; n = max(1, int(round(L / step)))
    out = []; j = 0
    for i in range(n + 1):
        s = L * i / n
        while j < len(cum) - 2 and cum[j + 1] < s: j += 1
        t = 0 if cum[j + 1] == cum[j] else (s - cum[j]) / (cum[j + 1] - cum[j])
        a, b = pts[j], pts[j + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out, L

lines = []
for c in chains:
    pts, L = resample(smooth(c['pts']), ARALIK)
    if L < 50: continue
    per = max(2, int(PARCA / ARALIK))
    i = 0
    while i < len(pts) - 1:
        seg = pts[i:i + per + 1]
        if len(seg) >= 2: lines.append(seg)
        i += per
log('HAT', len(chains), 'zincir,', len(lines), 'parca, toplam', round(sum(resample(c['pts'], 100)[1] for c in chains) / 100), 'm')

# ---------- 2) Landscape ve katman ----------
lands = []
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, u.Landscape):
        o, e = a.get_actor_bounds(False)
        names = [str(n) for n in a.get_target_layer_names()]
        try: edits = [str(l.get_editor_property('name')) for l in a.get_edit_layers_bp()]
        except Exception as ex: edits = ['?' + str(ex)[:60]]
        lands.append((a, [o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y], names, edits))
layer = u.load_asset(KATMAN_ASSET)
for a, b, names, edits in lands:
    log('LANDSCAPE', a.get_actor_label(), 'katman_var=' + str(KATMAN in names), 'edit_layers=' + str(edits), 'hedefler=' + str(names))
log('KATMAN_ASSET', bool(layer))

if MOD != 'paint':
    log('PROBE_BITTI (boyama yapilmadi)')
    raise SystemExit

assert layer, 'Katman asset bulunamadi: ' + KATMAN_ASSET

# ---------- 3) Yedek ----------
root = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
yd = root / 'Saved' / 'BalastV2_Yedek'; yd.mkdir(parents=True, exist_ok=True)
hedef = yd / ('TrainStatiton_Halka_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.umap')
shutil.copy2(root / 'Content' / 'Maps' / 'TrainStatiton_Halka.umap', hedef)
log('YEDEK', hedef)

# ---------- 4) Boya ----------
s = u.new_object(u.SplineComponent)
calls = 0; skipped = set()
pad = YARIM_GENISLIK + YUMUSAMA + 100
with u.ScopedEditorTransaction('Ray alti balast v2'):
    with u.ScopedSlowTask(len(lines), 'Raylarin alti balast ile boyaniyor...') as task:
        task.make_dialog(True)
        for seg in lines:
            if task.should_cancel():
                raise RuntimeError('Iptal edildi. Yapilan kismi geri almak icin Ctrl+Z.')
            task.enter_progress_frame(1)
            s.set_spline_points([u.Vector(x, y, 0.0) for x, y in seg], u.SplineCoordinateSpace.LOCAL, False)
            for k in range(len(seg)):
                s.set_spline_point_type(k, u.SplinePointType.CURVE, False)
            s.update_spline()
            xs = [p[0] for p in seg]; ys = [p[1] for p in seg]
            box = [min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad]
            for a, b, names, edits in lands:
                if box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3]:
                    continue
                if KATMAN not in names:
                    skipped.add(a.get_actor_label()); continue
                el = edits[0] if edits and not edits[0].startswith('?') else 'Layer'
                a.editor_apply_spline(s, YARIM_GENISLIK, YARIM_GENISLIK, YUMUSAMA, YUMUSAMA,
                                      0., 0., ALT_BOLUM, False, False, layer, el)
                calls += 1
if skipped:
    log('UYARI: bu landscape(ler)de', KATMAN, 'katmani yok, atlandi:', sorted(skipped))
log('BITTI', len(lines), 'parca,', calls, 'cagri. Harita KAYDEDILMEDI: begendiysen Ctrl+S, begenmediysen Ctrl+Z.')
