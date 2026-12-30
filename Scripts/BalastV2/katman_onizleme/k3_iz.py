# READ-ONLY: trace each LayerBlend layer input upstream (tree print)
import unreal as u
L=u.MaterialEditingLibrary
m=u.load_asset('/Game/Materials/M_IstasyonZemini')
def lab(e):
    c=e.get_class().get_name().replace('MaterialExpression','')
    for p in ['material_function','parameter_name','texture','r','u_tiling','mapping_scale','constant','const_a','const_b','input_name']:
        try:
            v=e.get_editor_property(p)
            if p in('const_a','const_b') and c not in('Multiply','Divide','Add'): continue
            c+=' %s=%s'%(p, v.get_path_name().split('.')[-1] if hasattr(v,'get_path_name') else v)
        except Exception: pass
    return c
def walk(owner,e,d,seen,lines):
    lines.append('  '*d+lab(e))
    if d>9 or e.get_name() in seen: return
    seen.add(e.get_name())
    try: ins=L.get_inputs_for_material_expression(owner,e)
    except Exception: ins=[]
    for x in ins:
        if x: walk(owner,x,d+1,seen,lines)
for e in L.get_material_expressions(m):
    if e.get_class().get_name()=='MaterialExpressionLandscapeLayerBlend':
        names=[str(l.get_editor_property('layer_name')) for l in e.get_editor_property('layers')]
        ins=L.get_inputs_for_material_expression(m,e)
        for n,x in zip(names,ins):
            lines=[]
            if x: walk(m,x,1,set(),lines)
            print('#### LAYER',n); print('\n'.join(lines))
# inside each MF: tree from outputs
ar=u.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets(u.ARFilter(package_paths=['/Game/Cevre'],recursive_paths=True,class_paths=[u.TopLevelAssetPath('/Script/Engine','MaterialFunction')])):
    f=u.load_asset(str(ad.package_name))
    print('#### MF',ad.package_name)
    for e in L.get_material_function_expressions(f):
        if e.get_class().get_name()=='MaterialExpressionTextureSample' or e.get_class().get_name()=='MaterialExpressionTextureSampleParameter2D':
            lines=[]; walk(f,e,1,set(),lines); print('\n'.join(lines))
