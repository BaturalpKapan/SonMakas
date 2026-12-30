import unreal, re
# READ-ONLY: list landscape-related python API (names + docstrings), and the edit layers of the two landscapes
KW = re.compile(r'height|layer|import|export|render_target|weight', re.I)
for cname in ['Landscape', 'LandscapeProxy', 'LandscapeEditorSubsystem', 'LandscapeSubsystem', 'LandscapeEditLayerBase', 'LandscapeEditLayer',
              'LandscapeLayerInfoObject', 'LandscapeBlueprintBrushBase', 'LandscapeEditorLibrary', 'LandscapeLibrary', 'LandscapeHeightfieldCollisionComponent']:
    c = getattr(unreal, cname, None)
    if c is None: print('== NO', cname); continue
    print('==', cname)
    for n in dir(c):
        if n.startswith('_'): continue
        if cname in ('Landscape', 'LandscapeProxy') and not KW.search(n): continue
        try: doc = (getattr(c, n).__doc__ or '').strip().replace('\n', ' | ')
        except Exception: doc = ''
        print('  ', n, '::', doc[:900])
other = [n for n in dir(unreal) if 'andscape' in n]
print('== unreal.*landscape*', other)
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for lab in ['Landscape3', 'Ag_Zemin_2_-1']:
    L = [a for a in acts if a.get_actor_label() == lab][0]
    for fn in ['get_edit_layers_count', 'get_edit_layers', 'get_layers_count', 'get_layer_count']:
        if hasattr(L, fn):
            try: print(lab, fn, getattr(L, fn)())
            except Exception as e: print(lab, fn, 'ERR', e)
    for fn in ['get_edit_layer_const', 'get_layer_const', 'get_edit_layer']:
        if hasattr(L, fn):
            for i in range(8):
                try:
                    o = getattr(L, fn)(i); print(lab, fn, i, o, o.get_editor_property('name') if o and hasattr(o, 'get_editor_property') else '')
                except Exception as e: print(lab, fn, i, 'ERR', e); break
print('DONE')
