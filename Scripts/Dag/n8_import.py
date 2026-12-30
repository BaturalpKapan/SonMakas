exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
L = LS['Ag_Zemin_2_-1']; assert str(L.get_edit_layers_bp()[1].get_name_bp()) == 'dag'
rt = rt_from_png(OUT + '/AgZemin_dag_yeni3_rg.png'); got, _ = rt_read(rt); assert got == png_vals(OUT + '/AgZemin_dag_yeni3.be16')
print('IMPORT', L.landscape_import_heightmap_from_render_target(rt, True, 1))
