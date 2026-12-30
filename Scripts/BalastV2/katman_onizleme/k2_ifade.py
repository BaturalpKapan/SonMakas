# READ-ONLY: expressions of M_IstasyonZemini and MF_Yuzey_* (tiling), balast MICs
import unreal as u, json, os
W='C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/katman_onizleme'
L=u.MaterialEditingLibrary
def desc(e):
    d={'cls':e.get_class().get_name(),'name':e.get_name()}
    for p in ['parameter_name','r','default_value','u_tiling','v_tiling','constant','const_a','const_b','texture','material_function','desc','layer_name','input_name']:
        try:
            v=e.get_editor_property(p)
            d[p]=v.get_path_name() if hasattr(v,'get_path_name') else (str(v) if not isinstance(v,(int,float,str)) else v)
        except Exception: pass
    return d
out={}
m=u.load_asset('/Game/Materials/M_IstasyonZemini')
ex=L.get_material_expressions(m)
out['mat']=[]
for e in ex:
    d=desc(e)
    if d['cls']=='MaterialExpressionLandscapeLayerBlend':
        d['layers']=[[str(l.get_editor_property('layer_name')),str(l.get_editor_property('blend_type'))] for l in e.get_editor_property('layers')]
        try: d['inputs']=[desc(x) if x else None for x in L.get_inputs_for_material_expression(m,e)]
        except Exception as er: d['inputs']='ERR '+str(er)
    if d['cls'] in ('MaterialExpressionMaterialFunctionCall','MaterialExpressionMultiply','MaterialExpressionLandscapeLayerCoords'):
        try: d['inputs']=[desc(x) if x else None for x in L.get_inputs_for_material_expression(m,e)]
        except Exception as er: d['inputs']='ERR '+str(er)
    out['mat'].append(d)
ar=u.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets(u.ARFilter(package_paths=['/Game/Cevre/Dag/Yuzeyler','/Game/Cevre/BrownMud','/Game/Cevre/FarmSoil','/Game/Cevre/LeafyGrass'],recursive_paths=True)):
    if str(ad.asset_class_path.asset_name)!='MaterialFunction': continue
    f=u.load_asset(str(ad.package_name))
    try: fe=L.get_material_function_expressions(f)
    except Exception as er: out[str(ad.package_name)]='ERR '+str(er); continue
    lst=[]
    for e in fe:
        d=desc(e)
        if d['cls'] in ('MaterialExpressionMultiply','MaterialExpressionFunctionOutput','MaterialExpressionTextureSample','MaterialExpressionDivide'):
            try: d['inputs']=[desc(x) if x else None for x in L.get_inputs_for_material_expression(f,e)] if hasattr(L,'get_inputs_for_material_expression') else None
            except Exception as er: d['inputs']='ERR '+str(er)
        lst.append(d)
    out[str(ad.package_name)]=lst
for p in ['/Game/Cevre/Dag/Tunel/SM_Tunel_Agzi/Materials/Balast','/Game/Cevre/Dag/Tunel/SM_Tunel_Tup_6m/Materials/Balast']:
    mi=u.load_asset(p)
    out[p]={'parent':mi.get_editor_property('parent').get_path_name() if mi.get_editor_property('parent') else None,
            'tex':[[str(t.parameter_info.name), t.parameter_value.get_path_name() if t.parameter_value else None] for t in mi.get_editor_property('texture_parameter_values')],
            'vec':[[str(t.parameter_info.name), str(t.parameter_value)] for t in mi.get_editor_property('vector_parameter_values')],
            'sc':[[str(t.parameter_info.name), t.parameter_value] for t in mi.get_editor_property('scalar_parameter_values')]}
json.dump(out,open(W+'/k2.json','w'),indent=1,ensure_ascii=False)
print('OK')
