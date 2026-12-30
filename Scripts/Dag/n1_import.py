exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab, k, nm in [('Landscape3', 'L3_DAG_yeni2', 'DAG'), ('Ag_Zemin_2_-1', 'AgZemin_dag_yeni2', 'dag')]:
    L = LS[lab]
    assert str(L.get_edit_layers_bp()[1].get_name_bp()) == nm
    rt = rt_from_png(OUT + '/%s_rg.png' % k)
    got, _ = rt_read(rt); assert got == png_vals(OUT + '/%s.be16' % k)
    print('IMPORT', lab, L.landscape_import_heightmap_from_render_target(rt, True, 1))
print('DONE')
