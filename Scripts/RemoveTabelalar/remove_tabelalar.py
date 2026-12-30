"""Run inside the open Unreal Editor. Deletes the TextRenderActor label signs from TrainStatiton_Halka and saves the level."""
import unreal as u, json, pathlib
W = pathlib.Path(r'C:\Users\TR\Desktop\UnrealProjects\SonMakas\Scripts\RemoveTabelalar')
EXPECTED = {'Tabela_M01','Tabela_M02','Tabela_M03','Tabela_P5','Ag_Tabela_M04','Ag_Tabela_M05','Ag_Tabela_P2','Ag_Tabela_P3','Ag_Tabela_P4'}
es = u.get_editor_subsystem(u.EditorActorSubsystem)
ls = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
level_path = world.get_path_name()
def main():
    print('REMOVE_LEVEL', level_path)
    if 'TrainStatiton_Halka' not in level_path:
        print('REMOVE_ABORT wrong level'); return
    actors = [a for a in es.get_all_level_actors() if isinstance(a, u.TextRenderActor)]
    def rec(a):
        t = a.get_actor_transform()
        return {'label': a.get_actor_label(), 'name': a.get_name(), 'folder': str(a.get_folder_path()),
                'location': [t.translation.x, t.translation.y, t.translation.z],
                'rotation': [t.rotation.rotator().roll, t.rotation.rotator().pitch, t.rotation.rotator().yaw],
                'scale': [t.scale3d.x, t.scale3d.y, t.scale3d.z],
                'text': str(a.text_render.get_editor_property('text'))}
    records = [rec(a) for a in actors]
    for r in records: print('REMOVE_FOUND', json.dumps(r, ensure_ascii=False))
    labels = {r['label'] for r in records}
    if len(actors) != 9 or any('Tabela' not in l for l in labels):
        print('REMOVE_ABORT count/labels unexpected', len(actors), sorted(labels)); return
    if labels != EXPECTED: print('REMOVE_WARN labels differ from expected list', sorted(labels ^ EXPECTED))
    (W/'before.json').write_text(json.dumps({'level': level_path, 'actors': records}, indent=1, ensure_ascii=False), encoding='utf-8')
    deleted = []
    for a in actors:
        l = a.get_actor_label()
        ok = es.destroy_actor(a)
        print('REMOVE_DESTROY', l, ok)
        if ok: deleted.append(l)
    saved = ls.save_current_level()
    print('REMOVE_SAVE', saved)
    left = [a.get_actor_label() for a in es.get_all_level_actors() if isinstance(a, u.TextRenderActor)]
    print('REMOVE_DONE deleted=%d remaining=%s' % (len(deleted), left))

main()
