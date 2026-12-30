import unreal as u
eas = u.get_editor_subsystem(u.UnrealEditorSubsystem)
print('WORLD', eas.get_editor_world().get_path_name())
cls = u.load_class(None, '/Script/SonMakas.StationSignal')
print('NATIVE CLASS', cls)
# reflected properties on native class
cdo = u.get_default_object(cls)
for p in ['GreenMaterial','RedMaterial','TreneBinWidgetClass','TreneBin','canShowWidget']:
    try: print('  CDO native', p, '=', cdo.get_editor_property(p))
    except Exception as e: print('  CDO native', p, 'ERR', e)
def chain(c):
    out=[]
    while c:
        out.append(c.get_path_name()); c = c.get_super_class() if hasattr(c,'get_super_class') else None
    return out
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
sig = [a for a in actors if 'signal' in a.get_actor_label().lower() or 'sinyal' in a.get_actor_label().lower() or a.get_class().get_name().lower().find('signal')>=0]
for a in sig:
    c = a.get_class()
    print('ACTOR', a.get_actor_label(), '| class', c.get_path_name(), '| isA StationSignal', isinstance(a, u.StationSignal) if hasattr(u,'StationSignal') else 'n/a')
    for p in ['GreenMaterial','RedMaterial','TreneBinWidgetClass']:
        try: print('   ', p, '=', a.get_editor_property(p))
        except Exception as e: print('   ', p, 'ERR', e)
# BP parents
for a in sig:
    c = a.get_class()
    if c.get_path_name().startswith('/Game'):
        bp = u.load_asset(c.get_path_name().rsplit('.',1)[0])
        try: print('BP', bp.get_path_name(), 'parent', bp.get_editor_property('parent_class'))
        except Exception as e: print('BP', c.get_path_name(), 'ERR', e)
        bcdo = u.get_default_object(c)
        for p in ['GreenMaterial','RedMaterial','TreneBinWidgetClass']:
            try: print('   BP CDO', p, '=', bcdo.get_editor_property(p))
            except Exception as e: print('   BP CDO', p, 'ERR', e)
# Train BP
for r in u.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name if False else []: pass
ar = u.AssetRegistryHelpers.get_asset_registry()
hits = [d for d in ar.get_all_assets() if 'Raybus' in str(d.asset_name)] if False else []
f = u.ARFilter(class_paths=[u.TopLevelAssetPath('/Script/Engine','Blueprint')], recursive_paths=True, package_paths=['/Game'])
for d in ar.get_assets(f):
    if 'SM_SonMakas_Raybus_Blueprint' in str(d.asset_name):
        bp = d.get_asset(); print('TRAINBP', bp.get_path_name(), 'parent', bp.get_editor_property('parent_class'))
        sds = u.get_engine_subsystem(u.SubobjectDataSubsystem)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        for h in handles:
            data = u.SubobjectDataBlueprintFunctionLibrary.get_data(h)
            obj = u.SubobjectDataBlueprintFunctionLibrary.get_object(data)
            if obj is None: continue
            tags = []
            try: tags = [str(t) for t in obj.get_editor_property('component_tags')]
            except Exception: pass
            print('   COMP', obj.get_name(), obj.get_class().get_name(), tags)
