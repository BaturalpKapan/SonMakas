"""Raylarin altini landscape 'Balast' katmaniyla boyar.

Calistirma (Output Log > Cmd):
  py "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastBoya/balast_boya.py"

- Ray konumlari paint_plan.json'dan gelir (traverslerin gercek geometrisinden cikarildi).
- Sadece Balast katmanina boya ekler; yukseklige ve ray/spline'lara dokunmaz.
- 1 m landscape ornekleme araliginda dis kenarin kirilmamasi icin traverslerin
  disina 50 cm omuz ve 150 cm yumusak gecis ekler; merkez hattini egri izler.
- Haritayi KAYDETMEZ. Begenmezsen tek Ctrl+Z ile geri alinir
  (Undo History'de adi: 'Balast kenarlarini duzgunlestir').
- Baslamadan once diskteki .umap dosyasini Saved/BalastBoya_Yedek'e kopyalar.
"""
import unreal as u, json, pathlib, shutil, datetime

W = pathlib.Path(__file__).parent
MAP = '/Game/Maps/TrainStatiton_Halka'
LAYER = '/Game/Maps/TrainStatiton_sharedassets/Balast_LayerInfo'
SHOULDER_CM = 50.0
MIN_FALLOFF_CM = 150.0
SUBDIVISIONS = 2

plan = json.loads((W / 'paint_plan.json').read_text())
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith(MAP + '.'), 'Once TrainStatiton_Halka haritasini ac.'
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(), 'Once oyunu durdur.'

# 1) Diskteki harita dosyasinin yedegi
root = pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
yedek = root / 'Saved' / 'BalastBoya_Yedek'
yedek.mkdir(parents=True, exist_ok=True)
hedef = yedek / ('TrainStatiton_Halka_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.umap')
shutil.copy2(root / 'Content' / 'Maps' / 'TrainStatiton_Halka.umap', hedef)
print('BALAST_YEDEK', hedef)

# 2) Landscape'ler ve Balast katmani
landscapes = []
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, u.Landscape):
        o, e = a.get_actor_bounds(False)
        landscapes.append((a, [o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y]))
assert landscapes, 'Haritada landscape bulunamadi.'
layer = u.load_asset(LAYER)
assert layer, 'Balast_LayerInfo bulunamadi: ' + LAYER
print('BALAST_LANDSCAPE', len(landscapes), 'YOL', len(plan['paths']))

# 3) Boyama: her ray parcasini gecici bir spline'a cevirip landscape'e uygula
falloff = max(plan['falloff_cm'], MIN_FALLOFF_CM)
s = u.new_object(u.SplineComponent)
calls = 0
with u.ScopedEditorTransaction('Balast kenarlarini duzgunlestir'):
    with u.ScopedSlowTask(len(plan['paths']), 'Raylarin alti Balast ile boyaniyor...') as task:
        task.make_dialog(True)
        for path in plan['paths']:
            if task.should_cancel():
                raise RuntimeError('Iptal edildi. Yapilan kismi geri almak icin Ctrl+Z.')
            task.enter_progress_frame(1, path['name'])
            points = path['points']
            widths = [width + SHOULDER_CM for width in path['widths']]
            # Ayni genislikteki ardisik noktalari tek parcada topla
            pieces, i = [], 0
            while i < len(points) - 1:
                j = i + 1
                if abs(widths[j] - widths[i]) < 1:
                    while j < len(points) - 1 and abs(widths[j + 1] - widths[i]) < 1:
                        j += 1
                pieces.append((points[i:j + 1], widths[i], widths[j]))
                i = j
            for pts, w0, w1 in pieces:
                pad = max(w0, w1) + falloff
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                box = [min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad]
                s.set_spline_points([u.Vector(*p) for p in pts], u.SplineCoordinateSpace.LOCAL, False)
                for k in range(len(pts)):
                    s.set_spline_point_type(k, u.SplinePointType.LINEAR, False)
                s.update_spline()
                for a, b in landscapes:
                    if box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3]:
                        continue
                    # (spline, bas/son genislik, bas/son yan yumusama, roll, roll, alt bolum,
                    #  yukselt=False, alcalt=False, boya katmani, edit layer)
                    a.editor_apply_spline(s, w0, w1, falloff, falloff, 0., 0., SUBDIVISIONS, False, False, layer, 'Layer')
                    calls += 1

print('BALAST_BITTI', len(plan['paths']), 'ray parcasi,', calls, 'boyama cagrisi. Harita KAYDEDILMEDI; begendiysen Ctrl+S.')
