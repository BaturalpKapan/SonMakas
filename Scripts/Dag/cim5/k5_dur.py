import unreal
try:
    unreal.unregister_slate_post_tick_callback(st['h']); print('stopped', st['n'], sorted(st['dt'])[len(st['dt'])//2])
except Exception as e: print('ERR', e)
