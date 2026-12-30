# SonMakas - P4 dagi icin hedef TargetPoint'leri (Z = hedef yukseklik, cm)
import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing = {a.get_actor_label(): a for a in sub.get_all_level_actors()}
HEDEFLER = [
    ('DAG_A_Zirve',     72500, -40500, 7000),
    ('DAG_B_DoguOmzu',  81500, -36000, 5000),
    ('DAG_C_TunelUstu', 88000, -39500, 3500),
    ('DAG_D_KBSirti',   67000, -32500, 2000),
    ('DAG_E_GuneyEtek', 66500, -45500, 1500),
]
for label, x, y, z in HEDEFLER:
    if label in existing:
        a = existing[label]; a.set_actor_location(unreal.Vector(x, y, z), False, False)
        print('DAG_HEDEF guncellendi', label, a.get_actor_location()); continue
    a = sub.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_folder_path('Dag/01_Hedefler')
    print('DAG_HEDEF eklendi', label, a.get_actor_location())
print('DAG_HEDEF_OK')
