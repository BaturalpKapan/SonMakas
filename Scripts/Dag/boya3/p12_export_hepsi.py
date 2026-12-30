import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
d = bo3.B3 + '/_sonraB'
import os; os.makedirs(d, exist_ok=True)
for lab, L in bo3.LS.items():
    for i in range(2): bo3.export_all(L, d, bo3.key(lab))
print('exported', len(bo3.LS))
