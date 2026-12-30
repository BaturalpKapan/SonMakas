# cim10: grass look - normals toward world up, dark-root/light-tip gradient (+AO), wider per-clump tint.
import unreal
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
m = unreal.load_asset("/Game/Cevre/Cim/Materials/M_Cim_Bitki")
ex = MEL.get_material_expressions(m)
def pn(e):
    try: return str(e.get_editor_property("parameter_name"))
    except Exception: return None
byname = {pn(e): e for e in ex if pn(e)}
assert "UcYukseklik" not in byname, "already applied"
nrm, ta, tb, ssg = byname["Normal"], byname["RenkVaryasyonA"], byname["RenkVaryasyonB"], byname["SubsurfaceGucu"]
muls = [e for e in ex if isinstance(e, unreal.MaterialExpressionMultiply)]
ssm = [e for e in muls if MEL.get_inputs_for_material_expression(m, e)[1] == ssg][0]
mul = [e for e in muls if e != ssm][0]
print("FOUND mul/ssm", mul.get_name(), ssm.get_name())
N = lambda c, x, y: MEL.create_material_expression(m, c, x, y)
C = MEL.connect_material_expressions
def sc(name, v, x, y, grp):
    e = N(unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", v)
    e.set_editor_property("group", grp); return e
# wider tint
ta.set_editor_property("default_value", unreal.LinearColor(0.72, 0.85, 0.60, 1))
tb.set_editor_property("default_value", unreal.LinearColor(1.18, 1.10, 0.80, 1))
# height gradient g = saturate(localZ / UcYukseklik)
lp = N(unreal.MaterialExpressionLocalPosition, -1400, -1200)
mk = N(unreal.MaterialExpressionComponentMask, -1250, -1200)
for c, v in zip("rgba", (False, False, True, False)): mk.set_editor_property(c, v)
uh = sc("UcYukseklik", 32.0, -1250, -1100, "Gorunum")
dv = N(unreal.MaterialExpressionDivide, -1100, -1200)
st = N(unreal.MaterialExpressionSaturate, -950, -1200)
print(C(lp, "", mk, ""), C(mk, "", dv, "A"), C(uh, "", dv, "B"), C(dv, "", st, ""))
kok = sc("KokKoyuluk", 0.35, -950, -1100, "Gorunum")
uc = sc("UcParlaklik", 1.2, -950, -1000, "Gorunum")
gl = N(unreal.MaterialExpressionLinearInterpolate, -800, -1100)
print(C(kok, "", gl, "A"), C(uc, "", gl, "B"), C(st, "", gl, "Alpha"))
m2 = N(unreal.MaterialExpressionMultiply, -250, -600)
print(C(mul, "", m2, "A"), C(gl, "", m2, "B"))
print("BC", MEL.connect_material_property(m2, "", MP.MP_BASE_COLOR))
print("SSSIN", C(m2, "", ssm, "A"))
# AO from gradient
kao = sc("KokAO", 0.4, -800, -950, "Gorunum")
one = N(unreal.MaterialExpressionConstant, -800, -880); one.set_editor_property("r", 1.0)
al = N(unreal.MaterialExpressionLinearInterpolate, -600, -950)
print(C(kao, "", al, "A"), C(one, "", al, "B"), C(st, "", al, "Alpha"))
print("AO", MEL.connect_material_property(al, "", MP.MP_AMBIENT_OCCLUSION))
# normals: lerp(tangent->world normal map, up, NormalYukari), world-space output
tr = N(unreal.MaterialExpressionTransform, -600, 0)
tr.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT)
tr.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
up = N(unreal.MaterialExpressionConstant3Vector, -600, 120); up.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 0))
ny = sc("NormalYukari", 0.85, -600, 200, "Gorunum")
nl = N(unreal.MaterialExpressionLinearInterpolate, -400, 0)
nz = N(unreal.MaterialExpressionNormalize, -250, 0)
print(C(nrm, "RGB", tr, ""), C(tr, "", nl, "A"), C(up, "", nl, "B"), C(ny, "", nl, "Alpha"), C(nl, "", nz, ""))
print("N", MEL.connect_material_property(nz, "", MP.MP_NORMAL))
m.set_editor_property("tangent_space_normal", False)
MEL.recompile_material(m)
print("STATS", MEL.get_statistics(m))
ci = unreal.load_asset("/Game/Cevre/Cim/Materials/MI_Cim_Celandine")
MEL.set_material_instance_scalar_parameter_value(ci, "UcYukseklik", 15.0)
MEL.update_material_instance(ci)
try:
    print("SAVE", unreal.EditorLoadingAndSavingUtils.save_packages([m.get_outermost(), ci.get_outermost()], False))
except Exception as e:
    print("SAVE ERR", e)
