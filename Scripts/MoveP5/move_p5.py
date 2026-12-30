"""Run inside the open editor. Mirrors every P5_Depo actor across the P5 track centreline (x = 62000)
so the platform sits on the +X side like P3 and the main station. Y and Z unchanged, yaw + 180."""
import unreal as u, json, pathlib
W=pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\MoveP5')
TRACK_X=62000.0
FOLDER='Halka20261123/03_Peronlar/P5_Depo'
es=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def rec(a):
    l=a.get_actor_location(); r=a.get_actor_rotation()
    return dict(label=a.get_actor_label(),cls=a.get_class().get_name(),folder=str(a.get_folder_path()),loc=[l.x,l.y,l.z],rot=[r.pitch,r.yaw,r.roll])
def main():
    assert 'TrainStatiton_Halka' in world.get_path_name(), world.get_path_name()
    assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor(), 'PIE running'
    acts=[a for a in es.get_all_level_actors() if str(a.get_folder_path())==FOLDER]
    before=[rec(a) for a in acts]
    labels=sorted(r['label'] for r in before)
    print('P5_FOUND', len(acts), labels)
    if len(acts)!=13 or not all(l.startswith('P5_Depo_') for l in labels):
        print('P5_ABORT unexpected actor set'); return
    if any(r['loc'][0]>TRACK_X for r in before):
        print('P5_ABORT some actor already on +X side'); return
    (W/'before.json').write_text(json.dumps({'track_x':TRACK_X,'actors':before},indent=1,ensure_ascii=False),encoding='utf-8')
    for a in acts:
        a.modify()
        l=a.get_actor_location(); r=a.get_actor_rotation()
        a.set_actor_location_and_rotation(u.Vector(2*TRACK_X-l.x,l.y,l.z), u.Rotator(pitch=r.pitch,yaw=r.yaw+180.0,roll=r.roll), False, False)
    after=[rec(a) for a in acts]
    (W/'after.json').write_text(json.dumps({'track_x':TRACK_X,'actors':after},indent=1,ensure_ascii=False),encoding='utf-8')
    for b,a in zip(before,after): print('P5_MOVED', a['label'], [round(v) for v in b['loc']], '->', [round(v) for v in a['loc']], 'yaw', round(b['rot'][1]), '->', round(a['rot'][1]))
    print('P5_SAVE', u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level())
main()
