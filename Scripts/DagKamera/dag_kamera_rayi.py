"""Dag peronu (P4) kamera turu icin Dag_KameraRayi'ni kurar.
Editorde calistir (PIE kapaliyken), Output Log -> Cmd:
  py "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/DagKamera/dag_kamera_rayi.py"

Ne yapar:
 1. P4 peronunun yanindaki dag sirtini (REZERV_Dis_Dag_Sirti) zemine isin atarak (line trace) olcer:
    zirve yuksekligi ve her yondeki etek uzakligi.
 2. Haritadaki Dag_KameraRayi'nin noktalarini yeniden yazar. Ray olusturmaz. Gol rayina dokunmaz.
 3. Yol: peron tarafindan baslar, dagin etegini ETEK_PAYI kadar disaridan dolasir.
    Peron tarafinda alcak, perondan uzak tarafta zirvenin ustune cikar, perona donerken alcalir.
    Her noktada zeminden en az MIN_ZEMIN_USTU yukarida kalir.
 4. Dag_BakisHedefi TargetPoint'ini yoksa olusturur, dagin ortasina (zirve yuksekliginin YARISINA) koyar.
Haritayi KAYDETMEZ. Ctrl+Z ile geri alinir.
"""
import unreal as u, json, math, pathlib

W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\DagKamera')

# ---- Ayarlar (cm). Begenmezsen degistirip tekrar calistir ----
NOKTA_SAYISI    = 12
ETEK_PAYI       = 15000.0  # peron tarafinda dag eteginden uzaklik
UZAK_ETEK_PAYI  = 20000.0  # perondan en uzak tarafta dag eteginden uzaklik
ALCAK_Z         = 3000.0   # peron tarafinda yerden yukseklik (peron zemini ustu)
ZIRVE_USTU_Z    = 3000.0   # uzak tarafta zirvenin bu kadar ustune cik
MIN_ZEMIN_USTU  = 1500.0   # kamera her noktada zeminden en az bu kadar yukarida
HEDEF_ORAN      = 0.5      # bakis hedefi yuksekligi = zirve * bu
YEDEK_MERKEZ    = (61000.0, -66000.0)
YEDEK_YARICAP   = (11000.0, 6500.0)
RAY_ADI, HEDEF_ADI = 'Dag_KameraRayi', 'Dag_BakisHedefi'

es = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()

def zemin(x, y, yok=None):
    hit = u.SystemLibrary.line_trace_single(world, u.Vector(x, y, 60000), u.Vector(x, y, -20000),
        u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], u.DrawDebugTrace.NONE, True)
    if hit is None: return yok
    t = hit.to_tuple()
    if not t[0]: return yok          # blocking_hit
    for v in t[4:6]:                 # location / impact_point
        if isinstance(v, u.Vector): return v.z
    return yok

def main():
    assert 'TrainStatiton_Halka' in world.get_path_name(), world.get_path_name()
    assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE calisiyor, once durdur'
    actors = es.get_all_level_actors()
    by = {a.get_actor_label(): a for a in actors}

    rz = by.get('REZERV_Dis_Dag_Sirti')
    cx, cy = (rz.get_actor_location().x, rz.get_actor_location().y) if rz else YEDEK_MERKEZ
    perons = [a for a in actors if a.get_actor_label().startswith('P4_Dag_Peron')]
    if perons:
        px = sum(a.get_actor_location().x for a in perons) / len(perons)
        py = sum(a.get_actor_location().y for a in perons) / len(perons)
        pz = max(a.get_actor_location().z for a in perons)
    else:
        px, py, pz = 53000.0, -51150.0, 0.0
    taban = zemin(px, py, pz) or 0.0

    # --- Zirveyi bul: dag alaninda 10 m aralikli izgara ---
    rx, ry = YEDEK_YARICAP[0] * 1.6, YEDEK_YARICAP[1] * 1.6
    tepe, tx, ty = -1e9, cx, cy
    step = 1000.0
    x = cx - rx
    while x <= cx + rx:
        y = cy - ry
        while y <= cy + ry:
            z = zemin(x, y)
            if z is not None and z > tepe: tepe, tx, ty = z, x, y
            y += step
        x += step
    H = tepe - taban
    print('DAG merkez', round(cx), round(cy), 'zirve', round(tx), round(ty), round(tepe), 'yukseklik', round(H), 'taban', round(taban))
    if H < 1000:
        print('UYARI: dag alaninda belirgin bir yukselti bulunamadi (H<10 m). Yedek olculer kullaniliyor.')
        H = 6000.0; tepe = taban + H

    # --- Her yondeki etek uzakligi: merkezden disari yuru, zemin taban+%15'in altina inince dur ---
    esik = taban + 0.15 * H
    def etek(aci):
        r = 0.0
        while r < 40000:
            z = zemin(cx + r * math.cos(aci), cy + r * math.sin(aci), taban)
            if z < esik: return max(r, 1000.0)
            r += 500.0
        return 40000.0

    a0 = math.atan2(py - cy, px - cx)
    print('PERON', round(px), round(py), 'aci', round(math.degrees(a0)), 'peron-dag merkezi', round(math.hypot(px - cx, py - cy)))

    pts, rapor = [], []
    for k in range(NOKTA_SAYISI):
        t = 2 * math.pi * k / NOKTA_SAYISI
        uzak = (1 - math.cos(t)) / 2        # 0 peron tarafi, 1 karsi taraf
        a = a0 + t
        r_et = etek(a)
        r = r_et + ETEK_PAYI + (UZAK_ETEK_PAYI - ETEK_PAYI) * uzak
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        z_plan = (taban + ALCAK_Z) * (1 - uzak) + (tepe + ZIRVE_USTU_Z) * uzak
        g = zemin(x, y, taban)
        z = max(z_plan, g + MIN_ZEMIN_USTU)
        pts.append(u.Vector(x, y, z))
        rapor.append(dict(i=k, etek=round(r_et), r=round(r), zemin=round(g), z=round(z)))

    with u.ScopedEditorTransaction('Dag kamera rayi'):
        rail = by[RAY_ADI]
        rsp = rail.get_components_by_class(u.SplineComponent)[0]
        once = [[p.x, p.y, p.z] for p in (rsp.get_location_at_spline_point(i, u.SplineCoordinateSpace.WORLD) for i in range(rsp.get_number_of_spline_points()))]
        rail.modify(); rsp.modify()
        rail.set_actor_location(pts[0], False, False)
        rsp.clear_spline_points(False)
        for p in pts: rsp.add_spline_point(p, u.SplineCoordinateSpace.WORLD, False)
        for i in range(len(pts)): rsp.set_spline_point_type(i, u.SplinePointType.CURVE, False)
        rsp.set_closed_loop(True, False)
        rsp.update_spline()
        try: rail.set_editor_property('lock_orientation_to_rail', False)
        except Exception as e: print('UYARI lock_orientation_to_rail:', e)

        hz = taban + H * HEDEF_ORAN
        hedef = by.get(HEDEF_ADI)
        if hedef is None:
            hedef = es.spawn_actor_from_class(u.TargetPoint, u.Vector(cx, cy, hz))
            hedef.set_actor_label(HEDEF_ADI)
            print('HEDEF olusturuldu', HEDEF_ADI)
        hedef.modify()
        hedef.set_actor_location(u.Vector(cx, cy, hz), False, False)

    W.mkdir(parents=True, exist_ok=True)
    if not (W / 'once.json').exists():
        (W / 'once.json').write_text(json.dumps({'noktalar': once}, indent=1), encoding='utf-8')
    (W / 'sonra.json').write_text(json.dumps({'dag': [cx, cy, taban, tepe], 'peron': [px, py], 'noktalar': rapor}, indent=1), encoding='utf-8')
    for r in rapor: print('NOKTA', r)
    print('HEDEF', round(cx), round(cy), round(hz))
    print('BITTI: Dag_KameraRayi', len(pts), 'nokta, kapali dongu. Harita kaydedilmedi.')

main()
