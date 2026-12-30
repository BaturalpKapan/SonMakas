exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab in LS: export(lab, 'D2')
for lab in LS: set_vis(lab, True, False)
print('DONE')
