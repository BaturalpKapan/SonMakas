import unreal, collections
w = unreal.EditorLevelLibrary.get_editor_world()
print('WORLD', w.get_path_name())
acts = unreal.EditorLevelLibrary.get_all_level_actors()
c = collections.Counter(a.get_class().get_name() for a in acts)
for k,v in sorted(c.items()): print('CLS', k, v)
for a in acts:
    n=a.get_actor_label().lower()
    if any(s in n for s in ['peron','platform','train','tren','signal','door','player','switch','makas','ray','rail']):
        print('ACT', a.get_actor_label(), a.get_class().get_name())
