import unreal
for n in ("Medium01_A","Medium01_B","Medium01_C","Medium02_A","Medium02_B","Celandine_A","Celandine_B","Celandine_C"):
    k = n.split("_")[0]
    a = unreal.load_asset("/Game/Cevre/Cim/%s/SM_Cim_%s" % (k, n))
    b = a.get_bounding_box()
    print("BOUNDS", n, round(b.min.z,1), round(b.max.z,1))
