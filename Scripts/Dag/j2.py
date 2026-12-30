exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab in LS: export(lab, 'F1')
print('TRACES', traces())
for lab in LS: set_vis(lab, False, True)
