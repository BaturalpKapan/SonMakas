"""Gol peronu kamera turu icin CameraRig_Rail'i yeniden kurar.
Editorde calistir:  Output Log -> Cmd kutusu ->  py "C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/GolKamera/gol_kamera_rayi.py"

Ne yapar (v2):
 1. Haritadaki WaterBodyLake'in kiyi cizgisini orneklerek golun seklini olcer.
 2. P3 peronunun (P3_Gol_Peron_*) ortasini bulur. Kamera turu peron tarafindan baslar.
 3. Raya NOKTA_SAYISI nokta koyar: her nokta kiyi cizgisinin KIYI_PAYI kadar disinda,
    yani yol golun kendi seklini takip eder. Peron tarafinda alcak (ALCAK_Z), karsi kiyiya
    gittikce yukselir (YUKSEK_Z), perona yaklasirken tekrar alcalir. Closed Loop.
 4. Gol_BakisHedefi varsa onu golun merkezine, suyun biraz ustune tasir.
 5. Eski spline noktalarini once/sonra json olarak bu klasore yazar. Ctrl+Z ile de geri alinir.
Haritayi KAYDETMEZ; begenirsen sen kaydet.
"""
import unreal as u, json, math, pathlib

W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\GolKamera')

# ---- Ayarlar (begenmezsen bunlari degistirip tekrar calistir) ----
NOKTA_SAYISI   = 12      # raydaki nokta sayisi
KIYI_PAYI      = 4000.0  # peron tarafinda kamera kiyinin kac cm disinda (baslangic/bitis)
UZAK_KIYI_PAYI = 9500.0  # perondan en uzak tarafta kamera kiyinin kac cm disinda
ALCAK_Z        = 600.0   # peron tarafinda su ustu yukseklik (cm)
YUKSEK_Z       = 6000.0  # karsi kiyida su ustu yukseklik (cm)
HEDEF_Z        = 150.0   # bakis hedefinin su ustu yuksekligi (cm)
YEDEK_MERKEZ   = (-12000.0, -60000.0, 0.0)  # gol bulunamazsa
YEDEK_YARICAP  = 7500.0

es = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()

def spline_of(actor):
    comps = actor.get_components_by_class(u.SplineComponent)
    return comps[0] if comps else None

def points_world(sp):
    n = sp.get_number_of_spline_points()
    return [sp.get_location_at_spline_point(i, u.SplineCoordinateSpace.WORLD) for i in range(n)]

def main():
    assert 'TrainStatiton_Halka' in world.get_path_name(), world.get_path_name()
    assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE calisiyor, once durdur'
    actors = es.get_all_level_actors()

    rails = [a for a in actors if isinstance(a, u.CameraRig_Rail)]
    print('RAY_BULUNDU', [a.get_actor_label() for a in rails])
    if len(rails) != 1:
        print('RAY_IPTAL: haritada tam 1 CameraRig_Rail olmali'); return
    rail = rails[0]
    rsp = spline_of(rail)

    # --- Gol olcumu ---
    lakes = [a for a in actors if a.get_class().get_name().startswith('WaterBodyLake')]
    if lakes:
        lsp = spline_of(lakes[0])
        L = lsp.get_spline_length()
        kiyi = [lsp.get_location_at_distance_along_spline(L * i / 360, u.SplineCoordinateSpace.WORLD) for i in range(360)]
        cx = sum(p.x for p in kiyi) / len(kiyi); cy = sum(p.y for p in kiyi) / len(kiyi)
        cz = lakes[0].get_actor_location().z
        kutup = [(math.atan2(p.y - cy, p.x - cx), math.hypot(p.x - cx, p.y - cy)) for p in kiyi]
        lr = sum(r for _, r in kutup) / len(kutup)
        print('GOL', lakes[0].get_actor_label(), 'merkez', round(cx), round(cy), round(cz), 'ort. yaricap', round(lr),
              'min', round(min(r for _, r in kutup)), 'max', round(max(r for _, r in kutup)))
    else:
        cx, cy, cz = YEDEK_MERKEZ; lr = YEDEK_YARICAP
        kutup = [(math.radians(d), lr) for d in range(360)]
        print('GOL bulunamadi, yedek degerler kullaniliyor')

    def kiyi_yaricapi(aci):
        # bu yondeki kiyi uzakligi: +-10 derece icindeki orneklerin ortalamasi
        def fark(a): return abs((a - aci + math.pi) % (2 * math.pi) - math.pi)
        yakin = [r for a, r in kutup if fark(a) < math.radians(10)]
        return sum(yakin) / len(yakin) if yakin else lr

    # --- Peron yonu: kamera buradan baslar ---
    perons = [a for a in actors if a.get_actor_label().startswith('P3_Gol_Peron')]
    if perons:
        px = sum(a.get_actor_location().x for a in perons) / len(perons)
        py = sum(a.get_actor_location().y for a in perons) / len(perons)
    else:
        px, py = -15077.0, -41500.0
    a0 = math.atan2(py - cy, px - cx)
    print('PERON', round(px), round(py), 'aci', round(math.degrees(a0)))

    before = [[p.x, p.y, p.z] for p in points_world(rsp)]

    new_pts = []
    for k in range(NOKTA_SAYISI):
        t = 2 * math.pi * k / NOKTA_SAYISI
        uzak = (1 - math.cos(t)) / 2          # 0 = peron tarafi, 1 = karsi kiyi
        a = a0 + t
        r = kiyi_yaricapi(a) + KIYI_PAYI + (UZAK_KIYI_PAYI - KIYI_PAYI) * uzak
        z = cz + ALCAK_Z + (YUKSEK_Z - ALCAK_Z) * uzak
        new_pts.append(u.Vector(cx + r * math.cos(a), cy + r * math.sin(a), z))

    with u.ScopedEditorTransaction('Gol kamera rayi'):
        rail.modify(); rsp.modify()
        rail.set_actor_location(u.Vector(cx, cy, cz + ALCAK_Z), False, False)
        rsp.clear_spline_points(False)
        for p in new_pts:
            rsp.add_spline_point(p, u.SplineCoordinateSpace.WORLD, False)
        for i in range(len(new_pts)):
            rsp.set_spline_point_type(i, u.SplinePointType.CURVE, False)
        rsp.set_closed_loop(True, False)
        rsp.update_spline()
        try:
            rail.set_editor_property('lock_orientation_to_rail', False)
        except Exception as e:
            print('UYARI lock_orientation_to_rail:', e)

        hedef = [a for a in actors if a.get_actor_label() == 'Gol_BakisHedefi']
        if hedef:
            hedef[0].modify()
            hedef[0].set_actor_location(u.Vector(cx, cy, cz + HEDEF_Z), False, False)
            print('HEDEF tasindi', round(cx), round(cy), round(cz + HEDEF_Z))
        else:
            print('HEDEF yok: Gol_BakisHedefi adli Target Point bulunamadi, atlandi')

    after = [[p.x, p.y, p.z] for p in points_world(rsp)]
    if not (W / 'once.json').exists():  # ilk halini koru, ustune yazma
        (W / 'once.json').write_text(json.dumps({'ray': rail.get_actor_label(), 'noktalar': before}, indent=1), encoding='utf-8')
    (W / 'sonra.json').write_text(json.dumps({'ray': rail.get_actor_label(), 'noktalar': after}, indent=1), encoding='utf-8')
    for i, p in enumerate(after):
        print('NOKTA', i, [round(v) for v in p])
    print('BITTI v5: ray', len(after), 'nokta, kapali dongu. Harita kaydedilmedi.')

main()
