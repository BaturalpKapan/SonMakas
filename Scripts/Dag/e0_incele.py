import unreal, re
# READ-ONLY probe
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
KW = re.compile(r'height|layer|import|export|render_target|visib', re.I)
print('LANDSCAPE', [n for n in dir(unreal.Landscape) if KW.search(n)])
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    print(lab, type(L).__name__, L.get_actor_location(), L.get_actor_scale3d())
    for i, e in enumerate(L.get_edit_layers_bp()):
        print('  layer', i, e.get_name_bp(), type(e).__name__)
    print('  methods', [n for n in dir(e) if not n.startswith('_')])
    for k in ['visible','b_visible','locked','alpha','heightmap_alpha','name']:
        try: print('   prop', k, e.get_editor_property(k))
        except Exception: pass
print('RL', [n for n in dir(unreal.RenderingLibrary) if 'render_target' in n or 'texture' in n.lower()])
print('LSUB', [n for n in dir(unreal.LandscapeSubsystem)] if hasattr(unreal,'LandscapeSubsystem') else None)
print('LES', [n for n in dir(unreal.LandscapeEditorSubsystem) if not n.startswith('_')] if hasattr(unreal,'LandscapeEditorSubsystem') else None)
print('DONE')
