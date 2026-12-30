import unreal, collections
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary
def assets(path, cls):
    f = unreal.ARFilter(package_paths=[path], recursive_paths=True, class_paths=[unreal.TopLevelAssetPath('/Script/Engine', cls)])
    return AR.get_assets(f)
def deps(pkg, depth=3, seen=None):
    seen = seen if seen is not None else set()
    if depth == 0: return seen
    o = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
    for d in AR.get_dependencies(pkg, o) or []:
        d = str(d)
        if d.startswith('/Game') and d not in seen:
            seen.add(d); deps(d, depth-1, seen)
    return seen
print('=== MATERIAL FUNCTIONS ===')
mf_tex = {}
for a in assets('/Game', 'MaterialFunction'):
    p = str(a.package_name)
    mf = unreal.load_asset(p)
    ins = []; outs = []
    try:
        for e in MEL.get_material_function_expressions(mf) if hasattr(MEL,'get_material_function_expressions') else []:
            if isinstance(e, unreal.MaterialExpressionFunctionInput): ins.append('%s(%s)' % (e.get_editor_property('input_name'), e.get_editor_property('input_type')))
            if isinstance(e, unreal.MaterialExpressionFunctionOutput): outs.append(str(e.get_editor_property('output_name')))
    except Exception as ex: ins.append('ERR %s' % ex)
    d = deps(p)
    tex = sorted(x for x in d if 'Texture' in str(unreal.EditorAssetLibrary.find_asset_data(x).asset_class_path.asset_name))
    mf_tex[p] = tex
    print('MF', p, '| IN', ins, '| OUT', outs, '| TEX', tex)
print('=== MATERIALS (non-Engine) ===')
mat_tex = {}
for a in assets('/Game', 'Material'):
    p = str(a.package_name)
    d = deps(p, 2)
    tex = sorted(x for x in d if 'Texture' in str(unreal.EditorAssetLibrary.find_asset_data(x).asset_class_path.asset_name))
    mat_tex[p] = tex
print('=== TEXTURES by folder ===')
by = collections.defaultdict(list)
for a in assets('/Game', 'Texture2D'):
    by[str(a.package_path)].append(str(a.asset_name))
used_mf = set(t for v in mf_tex.values() for t in v)
used_mat = {}
for m, v in mat_tex.items():
    for t in v: used_mat.setdefault(t, []).append(m)
for folder in sorted(by):
    names = sorted(by[folder])
    full = [folder + '/' + n for n in names]
    nmf = sum(1 for f in full if f in used_mf)
    mats = sorted(set(m for f in full for m in used_mat.get(f, [])))
    print('FOLDER', folder, len(names), 'tex | in MF:', nmf, '| mats:', mats[:4], '|', names[:12])
